from __future__ import annotations

import logging
import threading
import uuid
from io import StringIO
from pathlib import Path

from .config import RuntimeConfig
from .errors import (
    ExecutionNotFoundError,
    ExecutionStateError,
    MatlabExecutionError,
    MatlabUnavailableError,
    SessionBusyError,
)
from .execution import ExecutionRecord
from .startup import StartupScriptBuilder
from .variable_inspector import VariableInspector

logger = logging.getLogger(__name__)


class MatlabSession:
    def __init__(
        self,
        session_id: str,
        workspace_dir: Path,
        log_dir: Path,
        helper_dir: Path,
        config: RuntimeConfig,
        idle_ttl_sec: int,
    ):
        self.session_id = session_id
        self.workspace_dir = workspace_dir
        self.log_dir = log_dir
        self.helper_dir = helper_dir
        self.config = config
        self.idle_ttl_sec = idle_ttl_sec

        self._engine = None
        self._pid = 0
        self._matlab_version = config.matlab_version_hint
        self._executions: dict[str, ExecutionRecord] = {}
        self._active_execution_id: str | None = None
        self._closed = False
        self._last_access_monotonic = 0.0
        self._lock = threading.RLock()
        self._inspector = VariableInspector()
        self._startup_builder = StartupScriptBuilder(self.helper_dir)

    @property
    def pid(self) -> int:
        return self._pid

    @property
    def matlab_version(self) -> str:
        return self._matlab_version

    def touch(self):
        import time

        self._last_access_monotonic = time.monotonic()

    def idle_for_seconds(self) -> float:
        import time

        if not self._last_access_monotonic:
            return 0.0
        return time.monotonic() - self._last_access_monotonic

    def start(self, startup_code: list[str]):
        with self._lock:
            if self._engine is not None:
                return

            try:
                import matlab.engine
            except ImportError as error:
                raise MatlabUnavailableError(
                    "MATLAB Engine API for Python is not installed in this container."
                ) from error

            self.workspace_dir.mkdir(parents=True, exist_ok=True)
            self.log_dir.mkdir(parents=True, exist_ok=True)
            self.touch()

            self._engine = matlab.engine.start_matlab(
                option=self.config.matlab_startup_options
            )
            self._pid = int(self._engine.eval("feature('getpid')", nargout=1))
            self._matlab_version = str(self._engine.eval("version", nargout=1))

            bootstrap_log = self.log_dir / "startup.log"
            for command in self._startup_builder.build(
                session_id=self.session_id,
                workspace_dir=str(self.workspace_dir),
                startup_code=startup_code,
            ):
                result = self._run_eval(command, timeout_sec=self.config.startup_timeout_sec)
                with bootstrap_log.open("a", encoding="utf-8") as handle:
                    if result.stdout:
                        handle.write(result.stdout)
                    if result.stderr:
                        handle.write(result.stderr)
                    if result.error_message:
                        handle.write(result.error_message + "\n")
                if not result.success:
                    raise MatlabExecutionError(
                        f"Session bootstrap failed: {result.error_message}"
                    )

    def execute_code(self, code: str, async_mode: bool, timeout_sec: int) -> ExecutionRecord:
        with self._lock:
            self._ensure_open()
            self.touch()
            self._assert_session_not_busy()

            record = ExecutionRecord(execution_id=uuid.uuid4().hex)
            record.state = "running"
            future = self._engine.eval(
                code,
                nargout=0,
                stdout=record.stdout_buffer,
                stderr=record.stderr_buffer,
                background=True,
            )
            record.future = future
            self._executions[record.execution_id] = record
            self._active_execution_id = record.execution_id

            if async_mode:
                watcher = threading.Thread(
                    target=self._watch_execution,
                    args=(record, timeout_sec),
                    name=f"matlab-exec-{record.execution_id}",
                    daemon=True,
                )
                watcher.start()
                return record

        self._wait_for_execution(record, timeout_sec)
        return record

    def get_execution(self, execution_id: str) -> ExecutionRecord:
        with self._lock:
            self.touch()
            try:
                return self._executions[execution_id]
            except KeyError as error:
                raise ExecutionNotFoundError(
                    f"Execution '{execution_id}' was not found for session '{self.session_id}'."
                ) from error

    def cancel_execution(self, execution_id: str) -> ExecutionRecord:
        with self._lock:
            record = self.get_execution(execution_id)
            if record.is_terminal:
                raise ExecutionStateError(
                    f"Execution '{execution_id}' is already in terminal state '{record.state}'."
                )

            record.cancel_requested = True
            cancelled = bool(record.future.cancel())
            if cancelled:
                record.mark_terminal("cancelled", False, "Execution cancelled.")
                if self._active_execution_id == execution_id:
                    self._active_execution_id = None
            return record

    def get_variables(self) -> list[dict[str, str]]:
        self.touch()
        payload = self._engine.runtime_variable_info_json(200, nargout=1)
        return self._inspector.parse_variables(payload)

    def get_variable_detail(self, variable_name: str) -> str:
        self.touch()
        payload = self._engine.runtime_variable_detail(variable_name, 800, nargout=1)
        return self._inspector.parse_detail(payload)

    def close(self):
        with self._lock:
            if self._closed:
                return

            active_execution_id = self._active_execution_id
            if active_execution_id:
                record = self._executions.get(active_execution_id)
                if record and not record.is_terminal:
                    record.cancel_requested = True
                    try:
                        record.future.cancel()
                    except Exception:
                        logger.debug("Failed to cancel running execution during close.", exc_info=True)

            if self._engine is not None:
                try:
                    self._engine.quit()
                except Exception:
                    logger.debug("Failed to quit MATLAB engine cleanly.", exc_info=True)
            self._closed = True
            self._active_execution_id = None

    def current_state(self) -> str:
        with self._lock:
            if self._closed:
                return "closed"
            if self._active_execution_id:
                record = self._executions.get(self._active_execution_id)
                if record and not record.is_terminal:
                    return "busy"
            return "idle"

    def _watch_execution(self, record: ExecutionRecord, timeout_sec: int):
        try:
            self._wait_for_execution(record, timeout_sec)
        except Exception:
            logger.exception("Execution watcher crashed for session %s", self.session_id)

    def _wait_for_execution(self, record: ExecutionRecord, timeout_sec: int):
        try:
            if timeout_sec > 0:
                record.future.result(timeout=timeout_sec)
            else:
                record.future.result()

            if record.cancel_requested:
                record.mark_terminal("cancelled", False, "Execution cancelled.")
            else:
                record.mark_terminal("succeeded", True)
        except Exception as error:
            if record.cancel_requested:
                record.mark_terminal("cancelled", False, "Execution cancelled.")
            else:
                record.mark_terminal("failed", False, str(error))
        finally:
            with self._lock:
                if self._active_execution_id == record.execution_id:
                    self._active_execution_id = None

    def _run_eval(self, command: str, timeout_sec: int) -> ExecutionRecord:
        stdout_buffer = StringIO()
        stderr_buffer = StringIO()
        future = self._engine.eval(
            command,
            nargout=0,
            stdout=stdout_buffer,
            stderr=stderr_buffer,
            background=True,
        )
        record = ExecutionRecord(execution_id=uuid.uuid4().hex)
        record.future = future
        record.stdout_buffer = stdout_buffer
        record.stderr_buffer = stderr_buffer
        self._wait_for_execution(record, timeout_sec)
        return record

    def _assert_session_not_busy(self):
        if not self._active_execution_id:
            return
        record = self._executions.get(self._active_execution_id)
        if record and not record.is_terminal:
            raise SessionBusyError(
                f"Session '{self.session_id}' already has an active execution."
            )
        self._active_execution_id = None

    def _ensure_open(self):
        if self._closed or self._engine is None:
            raise MatlabUnavailableError(
                f"Session '{self.session_id}' is closed or failed to initialize."
            )
