"""
Structured Orchestration Error Hierarchy (v1.0.0)
Defines explicit, classified error types for the FullStackOrchestrator.
"""

from __future__ import annotations
from typing import Optional, Dict, Any


class OrchestrationError(Exception):
    """Base exception for all orchestration errors."""
    def __init__(
        self,
        message: str,
        is_retryable: bool = False,
        error_category: str = "GENERAL",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.is_retryable = is_retryable
        self.error_category = error_category
        self.details = details or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "details": self.details,
            "error_category": self.error_category,
            "error_type": self.__class__.__name__,
            "is_retryable": self.is_retryable,
            "message": self.message,
        }


class ValidationError(OrchestrationError):
    """Raised when specification or parameter validation fails."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, is_retryable=False, error_category="USER_INPUT", details=details)


class ContractError(OrchestrationError):
    """Raised when OpenAPI contract building or parsing fails."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, is_retryable=False, error_category="CONTRACT", details=details)


class GeneratorError(OrchestrationError):
    """Raised when code generation by a downstream factory fails."""
    def __init__(self, message: str, is_retryable: bool = True, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, is_retryable=is_retryable, error_category="GENERATOR", details=details)


class BuildVerificationError(OrchestrationError):
    """Raised when generated code compilation or static verification fails."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, is_retryable=False, error_category="BUILD", details=details)


class ArtifactConflictError(OrchestrationError):
    """Raised when duplicate artifact paths or manifest conflicts are detected."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, is_retryable=False, error_category="ARTIFACT_CONFLICT", details=details)


class SecurityViolationError(OrchestrationError):
    """Raised when secret patterns (keys, passwords, tokens) are detected in artifacts."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, is_retryable=False, error_category="SECURITY_VIOLATION", details=details)
