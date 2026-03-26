from pathlib import Path

from matlab_runtime_service.startup import StartupScriptBuilder


def test_startup_builder_includes_helper_path_and_session_metadata():
    builder = StartupScriptBuilder(Path("/tmp/helpers"))
    commands = builder.build("session-1", "/tmp/workspace", ["disp('hello');"])

    joined = "\n".join(commands)
    assert "addpath('/tmp/helpers')" in joined
    assert "__matlab_runtime_session_id__" in joined
    assert "cd('/tmp/workspace')" in joined
    assert "disp('hello');" in joined
