"""
Mobile Factory Core Module (v1.0.0)
Exposes production-ready infrastructure services, registries, contexts, configurations, lifecycle managers, and exceptions.
"""

from __future__ import annotations

from mobile_factory.core.enums import ExecutionMode, ServiceLifetime, PluginStatus
from mobile_factory.core.constants import (
    FACTORY_NAME,
    FACTORY_VERSION,
    FACTORY_BUILD_NUMBER,
    MINIMUM_PYTHON_VERSION,
    DEFAULT_MAX_WORKERS,
    DEFAULT_TIMEOUT_SECONDS,
    DEFAULT_LOG_LEVEL,
    ERR_CODE_GENERIC_FACTORY,
    ERR_CODE_CONFIG_INVALID,
    ERR_CODE_SERVICE_NOT_FOUND,
    ERR_CODE_PLUGIN_REGISTRATION,
    ERR_CODE_DI_RESOLUTION,
    ERR_CODE_LIFECYCLE_FAILURE,
    DEFAULT_FLUTTER_SDK_VERSION,
    DEFAULT_DART_SDK_VERSION,
    PLATFORM_ANDROID,
    PLATFORM_IOS,
    SUPPORTED_PLATFORMS,
    ARCH_CLEAN_ARCHITECTURE,
    ARCH_FEATURE_BASED,
    ARCH_MVVM,
    ARCH_MVC,
    SUPPORTED_ARCHITECTURES,
    STATE_RIVERPOD,
    STATE_BLOC,
    STATE_CUBIT,
    STATE_PROVIDER,
    STATE_GETX,
    SUPPORTED_STATE_MANAGEMENT,
    MINIMUM_TEST_COVERAGE_THRESHOLD,
    MAXIMUM_ALLOWED_CRITICAL_SECURITY_ISSUES,
)

from mobile_factory.core.exceptions import (
    MobileFactoryError,
    ConfigurationError,
    ServiceNotFoundError,
    PluginError,
    DependencyResolutionError,
    LifecycleError,
    MobileProjectAnalysisError,
    DartParsingError,
    ArchitectureDetectionError,
    MobileCodeGenerationError,
    MobileValidationError,
    MobileDeploymentError,
)

from mobile_factory.core.logging import ILogger, ConsoleLogger, NullLogger
from mobile_factory.core.environment import EnvironmentProfile
from mobile_factory.core.metadata import FactoryMetadata, VersionManager
from mobile_factory.core.config import FactoryConfiguration, ConfigurationLoader
from mobile_factory.core.capabilities import CapabilityRegistry
from mobile_factory.core.di import DependencyContainer
from mobile_factory.core.registry import ServiceRegistry, PluginRegistry, MobileRegistry
from mobile_factory.core.context import ExecutionContext
from mobile_factory.core.lifecycle import LifecycleManager

__all__ = [
    # Enums
    "ExecutionMode",
    "ServiceLifetime",
    "PluginStatus",
    # Constants
    "FACTORY_NAME",
    "FACTORY_VERSION",
    "FACTORY_BUILD_NUMBER",
    "MINIMUM_PYTHON_VERSION",
    "DEFAULT_MAX_WORKERS",
    "DEFAULT_TIMEOUT_SECONDS",
    "DEFAULT_LOG_LEVEL",
    "ERR_CODE_GENERIC_FACTORY",
    "ERR_CODE_CONFIG_INVALID",
    "ERR_CODE_SERVICE_NOT_FOUND",
    "ERR_CODE_PLUGIN_REGISTRATION",
    "ERR_CODE_DI_RESOLUTION",
    "ERR_CODE_LIFECYCLE_FAILURE",
    "DEFAULT_FLUTTER_SDK_VERSION",
    "DEFAULT_DART_SDK_VERSION",
    "PLATFORM_ANDROID",
    "PLATFORM_IOS",
    "SUPPORTED_PLATFORMS",
    "ARCH_CLEAN_ARCHITECTURE",
    "ARCH_FEATURE_BASED",
    "ARCH_MVVM",
    "ARCH_MVC",
    "SUPPORTED_ARCHITECTURES",
    "STATE_RIVERPOD",
    "STATE_BLOC",
    "STATE_CUBIT",
    "STATE_PROVIDER",
    "STATE_GETX",
    "SUPPORTED_STATE_MANAGEMENT",
    "MINIMUM_TEST_COVERAGE_THRESHOLD",
    "MAXIMUM_ALLOWED_CRITICAL_SECURITY_ISSUES",
    # Exceptions
    "MobileFactoryError",
    "ConfigurationError",
    "ServiceNotFoundError",
    "PluginError",
    "DependencyResolutionError",
    "LifecycleError",
    "MobileProjectAnalysisError",
    "DartParsingError",
    "ArchitectureDetectionError",
    "MobileCodeGenerationError",
    "MobileValidationError",
    "MobileDeploymentError",
    # Infrastructure Classes
    "ILogger",
    "ConsoleLogger",
    "NullLogger",
    "EnvironmentProfile",
    "FactoryMetadata",
    "VersionManager",
    "FactoryConfiguration",
    "ConfigurationLoader",
    "CapabilityRegistry",
    "DependencyContainer",
    "ServiceRegistry",
    "PluginRegistry",
    "MobileRegistry",
    "ExecutionContext",
    "LifecycleManager",
]
