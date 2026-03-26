from __future__ import annotations

import logging
from concurrent import futures

import grpc

from .config import RuntimeConfig
from .errors import abort_from_exception
from .proto_runtime import MESSAGES, SERVICE_NAME
from .resource_monitor import collect_process_stats
from .session_manager import SessionManager

logger = logging.getLogger(__name__)


def _deserialize(message_cls):
    return message_cls.FromString


def _serialize(message):
    return message.SerializeToString()


class MatlabRuntimeService:
    def __init__(self, manager: SessionManager, config: RuntimeConfig):
        self.manager = manager
        self.config = config

    def CreateSession(self, request, context):
        try:
            session = self.manager.create_session(
                workspace_dir=request.workspace_dir,
                startup_code=list(request.startup_code),
                idle_ttl_sec=request.idle_ttl_sec,
            )
            response = MESSAGES["CreateSessionResponse"]()
            response.session_id = session.session_id
            response.matlab_version = session.matlab_version
            response.pid = session.pid
            return response
        except Exception as error:
            abort_from_exception(context, error)

    def ExecuteCode(self, request, context):
        try:
            session = self.manager.get_session(request.session_id)
            timeout_sec = (
                request.timeout_sec
                if request.timeout_sec > 0
                else self.config.default_execution_timeout_sec
            )
            record = session.execute_code(
                code=request.code,
                async_mode=bool(request.async_mode),
                timeout_sec=timeout_sec,
            )
            response = MESSAGES["ExecuteCodeResponse"]()
            response.success = record.success
            response.stdout = record.stdout
            response.stderr = record.stderr
            response.error_message = record.error_message
            response.execution_id = record.execution_id
            response.state = record.state
            return response
        except Exception as error:
            abort_from_exception(context, error)

    def GetExecution(self, request, context):
        try:
            session = self.manager.get_session(request.session_id)
            record = session.get_execution(request.execution_id)
            response = MESSAGES["GetExecutionResponse"]()
            response.state = record.state
            response.success = record.success
            response.stdout = record.stdout if record.is_terminal else record.stdout_buffer.getvalue()
            response.stderr = record.stderr if record.is_terminal else record.stderr_buffer.getvalue()
            response.error_message = record.error_message
            return response
        except Exception as error:
            abort_from_exception(context, error)

    def CancelExecution(self, request, context):
        try:
            session = self.manager.get_session(request.session_id)
            record = session.cancel_execution(request.execution_id)
            response = MESSAGES["CancelExecutionResponse"]()
            response.cancelled = record.state == "cancelled"
            response.state = record.state
            response.message = record.error_message
            return response
        except Exception as error:
            abort_from_exception(context, error)

    def GetVariables(self, request, context):
        try:
            session = self.manager.get_session(request.session_id)
            variables = session.get_variables()
            response = MESSAGES["GetVariablesResponse"]()
            for item in variables:
                variable = response.variables.add()
                variable.name = item["name"]
                variable.class_name = item["class_name"]
                variable.size = item["size"]
                variable.preview = item["preview"]
            return response
        except Exception as error:
            abort_from_exception(context, error)

    def GetVariableDetail(self, request, context):
        try:
            session = self.manager.get_session(request.session_id)
            output = session.get_variable_detail(request.variable_name)
            response = MESSAGES["GetVariableDetailResponse"]()
            response.output = output
            return response
        except Exception as error:
            abort_from_exception(context, error)

    def CloseSession(self, request, context):
        try:
            success = self.manager.close_session(request.session_id)
            response = MESSAGES["CloseSessionResponse"]()
            response.success = success
            return response
        except Exception as error:
            abort_from_exception(context, error)

    def HealthCheck(self, request, context):
        del request, context
        sessions = self.manager.snapshot_sessions()
        response = MESSAGES["HealthCheckResponse"]()
        response.service_status = "SERVING"
        response.matlab_version = (
            sessions[0].matlab_version if sessions else self.config.matlab_version_hint
        )
        response.session_count = len(sessions)
        response.max_sessions = self.config.max_concurrent_sessions

        for session in sessions:
            stats = collect_process_stats(session.pid)
            item = response.sessions.add()
            item.session_id = session.session_id
            item.pid = session.pid
            item.state = session.current_state()
            item.cpu_percent = stats.cpu_percent
            item.memory_rss = stats.memory_rss

        return response


def create_grpc_server(manager: SessionManager, config: RuntimeConfig) -> grpc.Server:
    service = MatlabRuntimeService(manager, config)
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=config.grpc_worker_threads))

    methods = {
        "CreateSession": ("CreateSessionRequest", "CreateSessionResponse", service.CreateSession),
        "ExecuteCode": ("ExecuteCodeRequest", "ExecuteCodeResponse", service.ExecuteCode),
        "GetExecution": ("GetExecutionRequest", "GetExecutionResponse", service.GetExecution),
        "CancelExecution": ("CancelExecutionRequest", "CancelExecutionResponse", service.CancelExecution),
        "GetVariables": ("GetVariablesRequest", "GetVariablesResponse", service.GetVariables),
        "GetVariableDetail": (
            "GetVariableDetailRequest",
            "GetVariableDetailResponse",
            service.GetVariableDetail,
        ),
        "CloseSession": ("CloseSessionRequest", "CloseSessionResponse", service.CloseSession),
        "HealthCheck": ("HealthCheckRequest", "HealthCheckResponse", service.HealthCheck),
    }

    handlers = {}
    for method_name, (request_name, response_name, handler_fn) in methods.items():
        handlers[method_name] = grpc.unary_unary_rpc_method_handler(
            handler_fn,
            request_deserializer=_deserialize(MESSAGES[request_name]),
            response_serializer=_serialize,
        )

    generic_handler = grpc.method_handlers_generic_handler(SERVICE_NAME, handlers)
    server.add_generic_rpc_handlers((generic_handler,))
    return server
