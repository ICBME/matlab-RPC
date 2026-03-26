from matlab_runtime_service.proto_runtime import MESSAGES


def test_proto_runtime_messages_available():
    assert "CreateSessionRequest" in MESSAGES
    assert "HealthCheckResponse" in MESSAGES
