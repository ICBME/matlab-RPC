from __future__ import annotations

import logging
import shutil
import threading
import uuid
from pathlib import Path

from .config import RuntimeConfig
from .errors import SessionCapacityError, SessionNotFoundError
from .session import MatlabSession

logger = logging.getLogger(__name__)


class SessionManager:
    def __init__(self, config: RuntimeConfig, helper_dir: Path):
        self.config = config
        self.helper_dir = helper_dir
        self._sessions: dict[str, MatlabSession] = {}
        self._lock = threading.RLock()
        self._stopped = threading.Event()
        self.config.session_root.mkdir(parents=True, exist_ok=True)

        self._reaper = threading.Thread(
            target=self._cleanup_loop,
            name="matlab-session-reaper",
            daemon=True,
        )
        self._reaper.start()

    def create_session(
        self,
        workspace_dir: str,
        startup_code: list[str],
        idle_ttl_sec: int,
    ) -> MatlabSession:
        with self._lock:
            if len(self._sessions) >= self.config.max_concurrent_sessions:
                raise SessionCapacityError(
                    f"Session capacity reached ({self.config.max_concurrent_sessions})."
                )

            session_id = uuid.uuid4().hex
            root_dir = self.config.session_root / session_id
            session = MatlabSession(
                session_id=session_id,
                workspace_dir=Path(workspace_dir) if workspace_dir else root_dir / "workspace",
                log_dir=root_dir / "logs",
                helper_dir=self.helper_dir,
                config=self.config,
                idle_ttl_sec=idle_ttl_sec or self.config.default_idle_ttl_sec,
            )
            self._sessions[session_id] = session

        try:
            session.start(startup_code)
            return session
        except Exception:
            with self._lock:
                self._sessions.pop(session_id, None)
            shutil.rmtree(root_dir, ignore_errors=True)
            raise

    def get_session(self, session_id: str) -> MatlabSession:
        with self._lock:
            try:
                session = self._sessions[session_id]
            except KeyError as error:
                raise SessionNotFoundError(
                    f"Session '{session_id}' was not found."
                ) from error
        session.touch()
        return session

    def close_session(self, session_id: str) -> bool:
        with self._lock:
            session = self._sessions.pop(session_id, None)
        if session is None:
            raise SessionNotFoundError(f"Session '{session_id}' was not found.")
        session.close()
        shutil.rmtree(self.config.session_root / session_id, ignore_errors=True)
        return True

    def session_count(self) -> int:
        with self._lock:
            return len(self._sessions)

    def snapshot_sessions(self) -> list[MatlabSession]:
        with self._lock:
            return list(self._sessions.values())

    def shutdown(self):
        self._stopped.set()
        with self._lock:
            session_ids = list(self._sessions.keys())
        for session_id in session_ids:
            try:
                self.close_session(session_id)
            except Exception:
                logger.exception("Failed to close session %s during shutdown", session_id)

    def _cleanup_loop(self):
        while not self._stopped.wait(self.config.cleanup_interval_sec):
            for session in self.snapshot_sessions():
                if session.idle_ttl_sec <= 0:
                    continue
                if session.idle_for_seconds() < session.idle_ttl_sec:
                    continue
                logger.info("Closing idle session %s", session.session_id)
                try:
                    self.close_session(session.session_id)
                except Exception:
                    logger.exception("Failed to cleanup session %s", session.session_id)
