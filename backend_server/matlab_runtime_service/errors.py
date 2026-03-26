from __future__ import annotations

import grpc


class RuntimeServiceError(Exception):
    status_code = grpc.StatusCode.INTERNAL


class SessionNotFoundError(RuntimeServiceError):
    status_code = grpc.StatusCode.NOT_FOUND


class ExecutionNotFoundError(RuntimeServiceError):
    status_code = grpc.StatusCode.NOT_FOUND


class SessionCapacityError(RuntimeServiceError):
    status_code = grpc.StatusCode.RESOURCE_EXHAUSTED


class SessionBusyError(RuntimeServiceError):
    status_code = grpc.StatusCode.FAILED_PRECONDITION


class ExecutionStateError(RuntimeServiceError):
    status_code = grpc.StatusCode.FAILED_PRECONDITION


class MatlabUnavailableError(RuntimeServiceError):
    status_code = grpc.StatusCode.FAILED_PRECONDITION


class MatlabExecutionError(RuntimeServiceError):
    status_code = grpc.StatusCode.UNKNOWN


def abort_from_exception(context: grpc.ServicerContext, error: Exception):
    if isinstance(error, RuntimeServiceError):
        context.abort(error.status_code, str(error))
    context.abort(grpc.StatusCode.INTERNAL, str(error))
