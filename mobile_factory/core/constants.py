"""
Mobile Factory Core Infrastructure Constants (v1.0.0)
Defines factory versioning, default configuration values, error code constants, and operational limits.
"""

from __future__ import annotations
from typing import Final, List

# Core Factory Information
FACTORY_NAME: Final[str] = "Mobile Factory"
FACTORY_VERSION: Final[str] = "1.0.0"
FACTORY_BUILD_NUMBER: Final[str] = "20260806.1"
MINIMUM_PYTHON_VERSION: Final[str] = "3.11.0"

# Default Execution & Performance Parameters
DEFAULT_MAX_WORKERS: Final[int] = 4
DEFAULT_TIMEOUT_SECONDS: Final[int] = 300
DEFAULT_LOG_LEVEL: Final[str] = "INFO"

# Error Codes
ERR_CODE_GENERIC_FACTORY: Final[str] = "MF_ERR_000"
ERR_CODE_CONFIG_INVALID: Final[str] = "MF_ERR_100"
ERR_CODE_SERVICE_NOT_FOUND: Final[str] = "MF_ERR_200"
ERR_CODE_PLUGIN_REGISTRATION: Final[str] = "MF_ERR_300"
ERR_CODE_DI_RESOLUTION: Final[str] = "MF_ERR_400"
ERR_CODE_LIFECYCLE_FAILURE: Final[str] = "MF_ERR_500"

# Supported SDK and Framework Versions
DEFAULT_FLUTTER_SDK_VERSION: Final[str] = ">=3.19.0 <4.0.0"
DEFAULT_DART_SDK_VERSION: Final[str] = ">=3.3.0 <4.0.0"

# Target Mobile Platforms
PLATFORM_ANDROID: Final[str] = "android"
PLATFORM_IOS: Final[str] = "ios"
SUPPORTED_PLATFORMS: Final[List[str]] = [PLATFORM_ANDROID, PLATFORM_IOS]

# Architectural Pattern Identifiers
ARCH_CLEAN_ARCHITECTURE: Final[str] = "CLEAN_ARCHITECTURE"
ARCH_FEATURE_BASED: Final[str] = "FEATURE_BASED"
ARCH_MVVM: Final[str] = "MVVM"
ARCH_MVC: Final[str] = "MVC"
SUPPORTED_ARCHITECTURES: Final[List[str]] = [
    ARCH_CLEAN_ARCHITECTURE,
    ARCH_FEATURE_BASED,
    ARCH_MVVM,
    ARCH_MVC
]

# State Management Identifiers
STATE_RIVERPOD: Final[str] = "RIVERPOD"
STATE_BLOC: Final[str] = "BLOC"
STATE_CUBIT: Final[str] = "CUBIT"
STATE_PROVIDER: Final[str] = "PROVIDER"
STATE_GETX: Final[str] = "GETX"
SUPPORTED_STATE_MANAGEMENT: Final[List[str]] = [
    STATE_RIVERPOD,
    STATE_BLOC,
    STATE_CUBIT,
    STATE_PROVIDER,
    STATE_GETX
]

# Quality Gate Thresholds
MINIMUM_TEST_COVERAGE_THRESHOLD: Final[float] = 85.0
MAXIMUM_ALLOWED_CRITICAL_SECURITY_ISSUES: Final[int] = 0
