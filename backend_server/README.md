# MATLAB Runtime Service

Container-local Python gRPC service that manages multiple MATLAB Engine sessions.

## Features

- One gRPC session maps to one MATLAB Engine / one MATLAB process
- Headless execution with startup code injection
- Variable listing and detail inspection
- Async execution tracking and cancellation
- Session capacity control and idle cleanup

## Environment variables

- `GRPC_BIND_ADDRESS`: gRPC listen address, default `[::]:50051`
- `MAX_CONCURRENT_SESSIONS`: maximum live MATLAB sessions, default `2`
- `SESSION_ROOT`: root directory for per-session work/log folders, default `/tmp/matlab-runtime/sessions`
- `DEFAULT_IDLE_TTL_SEC`: default idle timeout for sessions, default `3600`
- `DEFAULT_EXECUTION_TIMEOUT_SEC`: default execution timeout, default `0` for unlimited
- `MATLAB_STARTUP_TIMEOUT_SEC`: timeout for bootstrap commands after MATLAB starts, default `180`
- `MATLAB_STARTUP_OPTIONS`: MATLAB startup options, default `-nodesktop -nosplash`
- `MATLAB_RUNTIME_VERSION`: optional explicit MATLAB version reported by `HealthCheck`

## Run

```bash
python3 -m matlab_runtime_service.main
```
