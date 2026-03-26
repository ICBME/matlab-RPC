from __future__ import annotations

import sys
from pathlib import Path


def main():
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

    from matlab_runtime_service.main import main as service_main

    service_main()


if __name__ == "__main__":
    main()
