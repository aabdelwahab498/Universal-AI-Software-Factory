"""
Mobile Factory Core Infrastructure Enums (v1.0.0)
Defines execution modes, service lifetimes, and plugin statuses.
"""

from __future__ import annotations
from enum import Enum, auto


class ExecutionMode(Enum):
    """Defines the active operational mode for a Mobile Factory session."""
    DEVELOPMENT = "DEVELOPMENT"
    TESTING = "TESTING"
    PRODUCTION = "PRODUCTION"
    BENCHMARK = "BENCHMARK"


class ServiceLifetime(Enum):
    """Defines the instantiation lifetime for registered services in the DI container."""
    SINGLETON = auto()
    TRANSIENT = auto()
    SCOPED = auto()


class PluginStatus(Enum):
    """Defines the active status of registered plugins."""
    UNLOADED = "UNLOADED"
    REGISTERED = "REGISTERED"
    INITIALIZED = "INITIALIZED"
    ACTIVE = "ACTIVE"
    DISABLED = "DISABLED"
    FAILED = "FAILED"
