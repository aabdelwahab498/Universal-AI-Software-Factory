"""
Mobile Factory Lifecycle Manager (v1.0.0)
Manages factory initialization, lifecycle event hooks, context cleanup, and execution teardown.
"""

from __future__ import annotations
import threading
from typing import List, Callable, Dict, Any
from mobile_factory.core.context import ExecutionContext
from mobile_factory.core.logging import ILogger, NullLogger
from mobile_factory.core.exceptions import LifecycleError


class LifecycleManager:
    """Manages factory execution lifecycle hooks (startup, pre-stage, post-stage, shutdown)."""

    def __init__(self, logger: ILogger = NullLogger()) -> None:
        self._lock = threading.RLock()
        self._logger = logger
        self._startup_hooks: List[Callable[[ExecutionContext], None]] = []
        self._shutdown_hooks: List[Callable[[ExecutionContext], None]] = []
        self._is_initialized: bool = False

    def register_startup_hook(self, hook: Callable[[ExecutionContext], None]) -> None:
        """Registers a callback hook executed upon factory session startup."""
        with self._lock:
            self._startup_hooks.append(hook)

    def register_shutdown_hook(self, hook: Callable[[ExecutionContext], None]) -> None:
        """Registers a callback hook executed upon factory session shutdown."""
        with self._lock:
            self._shutdown_hooks.append(hook)

    def initialize(self, context: ExecutionContext) -> None:
        """Executes all startup hooks and marks factory as initialized."""
        with self._lock:
            if self._is_initialized:
                return
            self._logger.info("Initializing Mobile Factory infrastructure...")
            for hook in self._startup_hooks:
                try:
                    hook(context)
                except Exception as e:
                    raise LifecycleError(f"Startup lifecycle hook failed: {e}") from e
            self._is_initialized = True
            context.record_stage("LIFECYCLE_INITIALIZATION", "COMPLETED")

    def shutdown(self, context: ExecutionContext) -> None:
        """Executes all shutdown hooks and performs context cleanup."""
        with self._lock:
            if not self._is_initialized:
                return
            self._logger.info("Shutting down Mobile Factory infrastructure...")
            for hook in self._shutdown_hooks:
                try:
                    hook(context)
                except Exception as e:
                    self._logger.error(f"Shutdown hook encountered error: {e}")
            self._is_initialized = False
            context.record_stage("LIFECYCLE_SHUTDOWN", "COMPLETED")

    @property
    def is_initialized(self) -> bool:
        """Returns initialization status."""
        with self._lock:
            return self._is_initialized
