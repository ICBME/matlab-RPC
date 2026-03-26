from __future__ import annotations

from dataclasses import dataclass

try:
    import psutil
except ImportError:  # pragma: no cover
    psutil = None


@dataclass
class ProcessStats:
    cpu_percent: float = 0.0
    memory_rss: int = 0


def collect_process_stats(pid: int) -> ProcessStats:
    if not pid or psutil is None:
        return ProcessStats()

    try:
        proc = psutil.Process(pid)
        return ProcessStats(
            cpu_percent=float(proc.cpu_percent(interval=0.0)),
            memory_rss=int(proc.memory_info().rss),
        )
    except Exception:
        return ProcessStats()
