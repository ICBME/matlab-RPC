from __future__ import annotations

from google.protobuf import descriptor_pb2, descriptor_pool, message_factory


PACKAGE = "matlab.runtime"
SERVICE_NAME = f"{PACKAGE}.MatlabRuntimeService"


def _field(
    message: descriptor_pb2.DescriptorProto,
    name: str,
    number: int,
    type_enum: int,
    label: int = descriptor_pb2.FieldDescriptorProto.LABEL_OPTIONAL,
    type_name: str = "",
):
    field = message.field.add()
    field.name = name
    field.number = number
    field.label = label
    field.type = type_enum
    if type_name:
        field.type_name = type_name


def _message(file_proto: descriptor_pb2.FileDescriptorProto, name: str):
    message = file_proto.message_type.add()
    message.name = name
    return message


def _build_file_descriptor() -> descriptor_pb2.FileDescriptorProto:
    file_proto = descriptor_pb2.FileDescriptorProto()
    file_proto.name = "matlab_runtime.proto"
    file_proto.package = PACKAGE
    file_proto.syntax = "proto3"

    create_session_request = _message(file_proto, "CreateSessionRequest")
    _field(create_session_request, "workspace_dir", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(
        create_session_request,
        "startup_code",
        2,
        descriptor_pb2.FieldDescriptorProto.TYPE_STRING,
        label=descriptor_pb2.FieldDescriptorProto.LABEL_REPEATED,
    )
    _field(create_session_request, "idle_ttl_sec", 3, descriptor_pb2.FieldDescriptorProto.TYPE_INT32)

    create_session_response = _message(file_proto, "CreateSessionResponse")
    _field(create_session_response, "session_id", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(create_session_response, "matlab_version", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(create_session_response, "pid", 3, descriptor_pb2.FieldDescriptorProto.TYPE_INT64)

    execute_code_request = _message(file_proto, "ExecuteCodeRequest")
    _field(execute_code_request, "session_id", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(execute_code_request, "code", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(execute_code_request, "async_mode", 3, descriptor_pb2.FieldDescriptorProto.TYPE_BOOL)
    _field(execute_code_request, "timeout_sec", 4, descriptor_pb2.FieldDescriptorProto.TYPE_INT32)

    execute_code_response = _message(file_proto, "ExecuteCodeResponse")
    _field(execute_code_response, "success", 1, descriptor_pb2.FieldDescriptorProto.TYPE_BOOL)
    _field(execute_code_response, "stdout", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(execute_code_response, "stderr", 3, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(execute_code_response, "error_message", 4, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(execute_code_response, "execution_id", 5, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(execute_code_response, "state", 6, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    get_execution_request = _message(file_proto, "GetExecutionRequest")
    _field(get_execution_request, "session_id", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(get_execution_request, "execution_id", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    get_execution_response = _message(file_proto, "GetExecutionResponse")
    _field(get_execution_response, "state", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(get_execution_response, "success", 2, descriptor_pb2.FieldDescriptorProto.TYPE_BOOL)
    _field(get_execution_response, "stdout", 3, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(get_execution_response, "stderr", 4, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(get_execution_response, "error_message", 5, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    cancel_execution_request = _message(file_proto, "CancelExecutionRequest")
    _field(cancel_execution_request, "session_id", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(cancel_execution_request, "execution_id", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    cancel_execution_response = _message(file_proto, "CancelExecutionResponse")
    _field(cancel_execution_response, "cancelled", 1, descriptor_pb2.FieldDescriptorProto.TYPE_BOOL)
    _field(cancel_execution_response, "state", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(cancel_execution_response, "message", 3, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    get_variables_request = _message(file_proto, "GetVariablesRequest")
    _field(get_variables_request, "session_id", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    variable_info = _message(file_proto, "VariableInfo")
    _field(variable_info, "name", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(variable_info, "class_name", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(variable_info, "size", 3, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(variable_info, "preview", 4, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    get_variables_response = _message(file_proto, "GetVariablesResponse")
    _field(
        get_variables_response,
        "variables",
        1,
        descriptor_pb2.FieldDescriptorProto.TYPE_MESSAGE,
        label=descriptor_pb2.FieldDescriptorProto.LABEL_REPEATED,
        type_name=f".{PACKAGE}.VariableInfo",
    )

    get_variable_detail_request = _message(file_proto, "GetVariableDetailRequest")
    _field(get_variable_detail_request, "session_id", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(get_variable_detail_request, "variable_name", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    get_variable_detail_response = _message(file_proto, "GetVariableDetailResponse")
    _field(get_variable_detail_response, "output", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    close_session_request = _message(file_proto, "CloseSessionRequest")
    _field(close_session_request, "session_id", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)

    close_session_response = _message(file_proto, "CloseSessionResponse")
    _field(close_session_response, "success", 1, descriptor_pb2.FieldDescriptorProto.TYPE_BOOL)

    _message(file_proto, "HealthCheckRequest")

    session_health = _message(file_proto, "SessionHealth")
    _field(session_health, "session_id", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(session_health, "pid", 2, descriptor_pb2.FieldDescriptorProto.TYPE_INT64)
    _field(session_health, "state", 3, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(session_health, "cpu_percent", 4, descriptor_pb2.FieldDescriptorProto.TYPE_DOUBLE)
    _field(session_health, "memory_rss", 5, descriptor_pb2.FieldDescriptorProto.TYPE_UINT64)

    health_check_response = _message(file_proto, "HealthCheckResponse")
    _field(health_check_response, "service_status", 1, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(health_check_response, "matlab_version", 2, descriptor_pb2.FieldDescriptorProto.TYPE_STRING)
    _field(health_check_response, "session_count", 3, descriptor_pb2.FieldDescriptorProto.TYPE_INT32)
    _field(health_check_response, "max_sessions", 4, descriptor_pb2.FieldDescriptorProto.TYPE_INT32)
    _field(
        health_check_response,
        "sessions",
        5,
        descriptor_pb2.FieldDescriptorProto.TYPE_MESSAGE,
        label=descriptor_pb2.FieldDescriptorProto.LABEL_REPEATED,
        type_name=f".{PACKAGE}.SessionHealth",
    )

    service = file_proto.service.add()
    service.name = "MatlabRuntimeService"
    methods = [
        ("CreateSession", "CreateSessionRequest", "CreateSessionResponse"),
        ("ExecuteCode", "ExecuteCodeRequest", "ExecuteCodeResponse"),
        ("GetExecution", "GetExecutionRequest", "GetExecutionResponse"),
        ("CancelExecution", "CancelExecutionRequest", "CancelExecutionResponse"),
        ("GetVariables", "GetVariablesRequest", "GetVariablesResponse"),
        ("GetVariableDetail", "GetVariableDetailRequest", "GetVariableDetailResponse"),
        ("CloseSession", "CloseSessionRequest", "CloseSessionResponse"),
        ("HealthCheck", "HealthCheckRequest", "HealthCheckResponse"),
    ]
    for name, request_type, response_type in methods:
        method = service.method.add()
        method.name = name
        method.input_type = f".{PACKAGE}.{request_type}"
        method.output_type = f".{PACKAGE}.{response_type}"

    return file_proto


_POOL = descriptor_pool.Default()
try:
    _POOL.Add(_build_file_descriptor())
except Exception:
    pass


def get_message_class(name: str):
    descriptor = _POOL.FindMessageTypeByName(f"{PACKAGE}.{name}")
    return message_factory.GetMessageClass(descriptor)


MESSAGES = {
    name: get_message_class(name)
    for name in [
        "CreateSessionRequest",
        "CreateSessionResponse",
        "ExecuteCodeRequest",
        "ExecuteCodeResponse",
        "GetExecutionRequest",
        "GetExecutionResponse",
        "CancelExecutionRequest",
        "CancelExecutionResponse",
        "GetVariablesRequest",
        "VariableInfo",
        "GetVariablesResponse",
        "GetVariableDetailRequest",
        "GetVariableDetailResponse",
        "CloseSessionRequest",
        "CloseSessionResponse",
        "HealthCheckRequest",
        "HealthCheckResponse",
        "SessionHealth",
    ]
}
