from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def _quote_matlab_string(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


class StartupScriptBuilder:
    def __init__(self, helper_dir: Path):
        self.helper_dir = helper_dir

    def build(self, session_id: str, workspace_dir: str, startup_code: list[str]) -> list[str]:
        started_at = datetime.now(timezone.utc).isoformat()
        commands = [
            f"addpath({_quote_matlab_string(str(self.helper_dir))});",
            f"assignin('base', 'mrtSessionId', {_quote_matlab_string(session_id)});",
            f"assignin('base', 'mrtStartedAt', {_quote_matlab_string(started_at)});",
            f"assignin('base', 'mrtWorkspace', {_quote_matlab_string(workspace_dir)});",
        ]

        if workspace_dir:
            commands.append(
                "try; "
                f"cd({_quote_matlab_string(workspace_dir)}); "
                "catch runtimeSessionStartupError; "
                "disp(getReport(runtimeSessionStartupError, 'extended')); "
                "end;"
            )

        for snippet in startup_code:
            if snippet.strip():
                commands.append(
                    "try; "
                    f"{snippet} "
                    "catch runtimeUserStartupError; "
                    "disp(getReport(runtimeUserStartupError, 'extended')); "
                    "end;"
                )

        return commands
