from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from io import StringIO
from typing import Any


TERMINAL_STATES = {"succeeded", "failed", "cancelled"}


@dataclass
class ExecutionRecord:
    execution_id: str
    state: str = "queued"
    success: bool = False
    stdout_buffer: StringIO = field(default_factory=StringIO)
    stderr_buffer: StringIO = field(default_factory=StringIO)
    stdout: str = ""
    stderr: str = ""
    error_message: str = ""
    future: Any = None
    cancel_requested: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None

    def finalize_buffers(self):
        self.stdout = self.stdout_buffer.getvalue()
        self.stderr = self.stderr_buffer.getvalue()

    def mark_terminal(self, state: str, success: bool, error_message: str = ""):
        self.finalize_buffers()
        self.state = state
        self.success = success
        self.error_message = error_message
        self.completed_at = datetime.now(timezone.utc)

    @property
    def is_terminal(self) -> bool:
        return self.state in TERMINAL_STATES
