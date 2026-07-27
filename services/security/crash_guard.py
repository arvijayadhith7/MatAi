import logging
import traceback
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from services.security.sandbox import SecurityValidationError, ExecutionTimeoutError
from services.security.audit import log_security_event

logger = logging.getLogger("CrashGuard")

def register_crash_guards(app: FastAPI) -> None:
    """Registers exception handlers to ensure high availability and prevent process crashes."""

    @app.exception_handler(SecurityValidationError)
    async def security_validation_exception_handler(request: Request, exc: SecurityValidationError):
        logger.warning(f"[CrashGuard] Security violation blocked on {request.url.path}: {exc}")
        log_security_event("SECURITY_VIOLATION_BLOCKED", f"Path: {request.url.path}, Error: {str(exc)}")
        return JSONResponse(
            status_code=400,
            content={"error": "Security Check Failed", "detail": "The request contains invalid or disallowed operations."}
        )

    @app.exception_handler(ExecutionTimeoutError)
    async def execution_timeout_exception_handler(request: Request, exc: ExecutionTimeoutError):
        logger.error(f"[CrashGuard] Code execution timeout on {request.url.path}: {exc}")
        log_security_event("EXECUTION_TIMEOUT", f"Path: {request.url.path}, Error: {str(exc)}")
        return JSONResponse(
            status_code=408,
            content={"error": "Execution Timeout", "detail": "The operation timed out during processing."}
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(f"[CrashGuard] Invalid request structure on {request.url.path}: {exc}")
        return JSONResponse(
            status_code=422,
            content={"error": "Invalid Input Data", "detail": "The payload provided does not match required schema."}
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        """Catches all unhandled exceptions to prevent server crash or stack trace leaks."""
        logger.error(f"[CrashGuard] Caught unhandled exception on {request.url.path}: {exc}")
        logger.error(traceback.format_exc())
        log_security_event("UNHANDLED_EXCEPTION", f"Path: {request.url.path}, Type: {type(exc).__name__}, Error: {str(exc)}")
        
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal Processing Error",
                "detail": "An internal server error occurred. The security guard captured the error safely."
            }
        )
