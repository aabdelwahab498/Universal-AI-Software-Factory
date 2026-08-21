# factory_backend/__init__.py
"""Canonical Backend Factory for Universal AI Software Factory.
Owns ASP.NET Core Clean Architecture production code generation.
"""

from .backend_generator import BackendCodeGenerator

__all__ = ["BackendCodeGenerator"]
