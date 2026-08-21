"""
Mobile Factory Exceptions Hierarchy (v1.0.0)
Defines structured, error-coded exception types for all Mobile Factory infrastructure and domain layers.
"""

from __future__ import annotations
from typing import Optional, Dict, Any
from mobile_factory.core.constants import ERR_CODE_GENERIC_FACTORY


class MobileFactoryError(Exception):
    """Base exception for all Mobile Factory infrastructure and pipeline errors."""

    def __init__(
        self,
        message: str,
        error_code: str = ERR_CODE_GENERIC_FACTORY,
        details: Optional[Dict[str, Any]] = None
    ) -> None:
        super().__init__(f"[{error_code}] {message}")
        self.message = message
        self.error_code = error_code
        self.details = details or {}

    def to_dict(self) -> Dict[str, Any]:
        """Serializes error details to a dictionary."""
        return {
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details
        }


class ConfigurationError(MobileFactoryError):
    """Raised when factory or session configuration is invalid or missing."""
    pass


class ServiceNotFoundError(MobileFactoryError):
    """Raised when a requested service is not registered in the service registry or DI container."""
    pass


class PluginError(MobileFactoryError):
    """Raised when plugin registration, loading, or execution fails."""
    pass


class DependencyResolutionError(MobileFactoryError):
    """Raised when dependency injection container resolution fails."""
    pass


class LifecycleError(MobileFactoryError):
    """Raised when factory initialization or shutdown lifecycle hooks encounter errors."""
    pass


class MobileProjectAnalysisError(MobileFactoryError):
    """Raised when mobile project analysis or topology scanning fails."""
    pass


class DartParsingError(MobileFactoryError):
    """Raised when Dart source code AST parsing fails."""
    pass


class ArchitectureDetectionError(MobileFactoryError):
    """Raised when high-level mobile architecture pattern detection fails."""
    pass


class MobileCodeGenerationError(MobileFactoryError):
    """Raised when Flutter/Dart code synthesis encounters an unrecoverable error."""
    pass


class MobileValidationError(MobileFactoryError):
    """Raised when generated Flutter code fails Quality Gate validation checks."""
    pass


class MobileDeploymentError(MobileFactoryError):
    """Raised when native mobile build (APK/AAB/IPA) or deployment fails."""
    pass
