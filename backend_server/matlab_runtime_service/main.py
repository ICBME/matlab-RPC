from __future__ import annotations

import logging
import os
import signal
from pathlib import Path

from .config import RuntimeConfig, ensure_matlab_environment
from .server import create_grpc_server
from .session_manager import SessionManager


def _configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def main():
    _configure_logging()
    logger = logging.getLogger("matlab_runtime_service")

    config = RuntimeConfig.from_env()
    ensure_matlab_environment(config)
    helper_dir = Path(__file__).resolve().parent / "matlab_code"
    manager = SessionManager(config=config, helper_dir=helper_dir)
    server = create_grpc_server(manager, config)
    server.add_insecure_port(config.grpc_bind_address)
    server.start()

    logger.info("MATLAB runtime service listening on %s", config.grpc_bind_address)
    logger.info(
        "Configured capacity=%s matlab_version_hint=%s matlab_root=%s license=%s path_has_matlab=%s",
        config.max_concurrent_sessions,
        config.matlab_version_hint,
        config.matlab_root,
        bool(config.mlm_license_file),
        "/opt/matlab" in os.environ.get("PATH", ""),
    )

    def _shutdown(*_args):
        logger.info("Shutting down MATLAB runtime service")
        manager.shutdown()
        server.stop(5)

    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)
    server.wait_for_termination()


if __name__ == "__main__":
    main()
