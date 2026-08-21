"""
Runtime Verification Error Hierarchy (v1.0.0)
Structured error classes for runtime verification failures.
"""

from __future__ import annotations
from typing import Optional, Dict, Any


class RuntimeVerificationError(Exception):
    """Base error for all runtime verification failures."""

    def __init__(self, message: str, category: str = "RUNTIME_VERIFICATION", details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.category = category
        self.details = details or {}


class ProcessStartupError(RuntimeVerificationError):
    """Raised when process startup fails or times out before TCP readiness."""

    def __init__(self, message: str, exit_code: Optional[int] = None, stdout: str = "", stderr: str = ""):
        super().__init__(message, category="PROCESS_STARTUP")
        self.exit_code = exit_code
        self.stdout = stdout
        self.stderr = stderr


class PortBindError(RuntimeVerificationError):
    """Raised when a port cannot be bound or is already occupied."""

    def __init__(self, message: str, port: int):
        super().__init__(message, category="PORT_BIND")
        self.port = port


class HttpVerificationError(RuntimeVerificationError):
    """Raised when live HTTP requests fail or return unexpected status/headers/body."""

    def __init__(self, message: str, status_code: Optional[int] = None, response_body: str = ""):
        super().__init__(message, category="HTTP_VERIFICATION")
        self.status_code = status_code
        self.response_body = response_body


class DatabaseRuntimeError(RuntimeVerificationError):
    """Raised when database connection or DDL/CRUD query execution fails."""

    def __init__(self, message: str, engine: str):
        super().__init__(message, category="DATABASE_RUNTIME")
        self.engine = engine


class EnvironmentGapError(RuntimeVerificationError):
    """Raised when a required service daemon is unavailable in the environment."""

    def __init__(self, message: str, service_name: str, host: str, port: int):
        super().__init__(message, category="ENVIRONMENT_GAP")
        self.service_name = service_name
        self.host = host
        self.port = port
