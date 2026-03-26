from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path


def _read_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    return int(value)


def _detect_matlab_version() -> str:
    explicit = os.getenv("MATLAB_RUNTIME_VERSION", "").strip()
    if explicit:
        return explicit

    matlab_root = os.getenv("MATLAB_ROOT", "").strip()
    if matlab_root:
        match = re.search(r"(R\d{4}[ab])", matlab_root)
        if match:
            return match.group(1)

    path_value = os.getenv("PATH", "")
    match = re.search(r"(R\d{4}[ab])", path_value)
    if match:
        return match.group(1)

    return "unknown"


def _detect_matlab_root() -> Path | None:
    explicit = os.getenv("MATLAB_ROOT", "").strip()
    if explicit:
        path = Path(explicit)
        if path.exists():
            return path

    candidates = sorted(Path("/opt/matlab").glob("R*/bin/matlab"))
    if candidates:
        return candidates[-1].parent.parent

    return None


def _detect_license_file(matlab_root: Path | None) -> str:
    explicit = os.getenv("MLM_LICENSE_FILE", "").strip()
    if explicit:
        return explicit

    if matlab_root is not None:
        candidate = matlab_root / "license.lic"
        if candidate.exists():
            return str(candidate)

    return ""


@dataclass(frozen=True)
class RuntimeConfig:
    grpc_bind_address: str
    max_concurrent_sessions: int
    session_root: Path
    default_idle_ttl_sec: int
    cleanup_interval_sec: int
    default_execution_timeout_sec: int
    startup_timeout_sec: int
    matlab_startup_options: str
    grpc_worker_threads: int
    matlab_version_hint: str
    matlab_root: Path | None
    mlm_license_file: str

    @classmethod
    def from_env(cls) -> "RuntimeConfig":
        session_root = Path(os.getenv("SESSION_ROOT", "/tmp/matlab-runtime/sessions"))
        matlab_root = _detect_matlab_root()
        return cls(
            grpc_bind_address=os.getenv("GRPC_BIND_ADDRESS", "[::]:50051"),
            max_concurrent_sessions=_read_int("MAX_CONCURRENT_SESSIONS", 2),
            session_root=session_root,
            default_idle_ttl_sec=_read_int("DEFAULT_IDLE_TTL_SEC", 3600),
            cleanup_interval_sec=_read_int("SESSION_CLEANUP_INTERVAL_SEC", 30),
            default_execution_timeout_sec=_read_int("DEFAULT_EXECUTION_TIMEOUT_SEC", 0),
            startup_timeout_sec=_read_int("MATLAB_STARTUP_TIMEOUT_SEC", 180),
            matlab_startup_options=os.getenv(
                "MATLAB_STARTUP_OPTIONS", "-nodesktop -nosplash"
            ),
            grpc_worker_threads=_read_int("GRPC_WORKER_THREADS", 16),
            matlab_version_hint=_detect_matlab_version(),
            matlab_root=matlab_root,
            mlm_license_file=_detect_license_file(matlab_root),
        )


def ensure_matlab_environment(config: RuntimeConfig):
    if config.matlab_root is not None:
        os.environ.setdefault("MATLAB_ROOT", str(config.matlab_root))
        matlab_bin = str(config.matlab_root / "bin")
        path_entries = os.environ.get("PATH", "").split(":")
        if matlab_bin not in path_entries:
            os.environ["PATH"] = matlab_bin + ":" + os.environ.get("PATH", "")

    if config.mlm_license_file:
        os.environ.setdefault("MLM_LICENSE_FILE", config.mlm_license_file)
