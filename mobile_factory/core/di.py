"""
Dependency Injection Container (v1.0.0)
Provides thread-safe service registration, lifetime management (Singleton, Transient, Scoped), and dependency injection resolution.
"""

from __future__ import annotations
import threading
from typing import Dict, Any, Type, Callable, Optional
from mobile_factory.core.enums import ServiceLifetime
from mobile_factory.core.exceptions import DependencyResolutionError


class ServiceDescriptor:
    """Internal descriptor storing service binding definitions and instances."""

    def __init__(
        self,
        service_type: Type[Any],
        implementation_factory: Callable[..., Any],
        lifetime: ServiceLifetime = ServiceLifetime.SINGLETON
    ) -> None:
        self.service_type = service_type
        self.implementation_factory = implementation_factory
        self.lifetime = lifetime
        self.singleton_instance: Optional[Any] = None


class DependencyContainer:
    """Thread-safe dependency injection container providing IoC service resolution."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._descriptors: Dict[Type[Any], ServiceDescriptor] = {}

    def register_singleton(
        self,
        service_type: Type[Any],
        instance_or_factory: Any
    ) -> None:
        """Registers a singleton service instance or factory function."""
        with self._lock:
            if callable(instance_or_factory) and not isinstance(instance_or_factory, type):
                descriptor = ServiceDescriptor(
                    service_type=service_type,
                    implementation_factory=instance_or_factory,
                    lifetime=ServiceLifetime.SINGLETON
                )
            else:
                descriptor = ServiceDescriptor(
                    service_type=service_type,
                    implementation_factory=lambda: instance_or_factory,
                    lifetime=ServiceLifetime.SINGLETON
                )
                descriptor.singleton_instance = instance_or_factory if not callable(instance_or_factory) else None

            self._descriptors[service_type] = descriptor

    def register_transient(
        self,
        service_type: Type[Any],
        factory_func: Callable[..., Any]
    ) -> None:
        """Registers a transient service factory (instantiated on every resolution)."""
        with self._lock:
            descriptor = ServiceDescriptor(
                service_type=service_type,
                implementation_factory=factory_func,
                lifetime=ServiceLifetime.TRANSIENT
            )
            self._descriptors[service_type] = descriptor

    def resolve(self, service_type: Type[Any]) -> Any:
        """Resolves a registered service instance by interface or class type."""
        with self._lock:
            descriptor = self._descriptors.get(service_type)
            if not descriptor:
                raise DependencyResolutionError(
                    f"No registration found for service type '{service_type.__name__}'."
                )

            if descriptor.lifetime == ServiceLifetime.SINGLETON:
                if descriptor.singleton_instance is None:
                    descriptor.singleton_instance = descriptor.implementation_factory()
                return descriptor.singleton_instance
            elif descriptor.lifetime == ServiceLifetime.TRANSIENT:
                return descriptor.implementation_factory()
            else:
                raise DependencyResolutionError(f"Unsupported lifetime: {descriptor.lifetime}")

    def is_registered(self, service_type: Type[Any]) -> bool:
        """Checks if a service type is registered in the container."""
        with self._lock:
            return service_type in self._descriptors

    def clear(self) -> None:
        """Clears all service descriptors and singleton instances."""
        with self._lock:
            self._descriptors.clear()
