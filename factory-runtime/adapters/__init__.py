"""
Factory Runtime Adapters Package (v1.0.0)
Provides architectural adapters translating external specifications into factory inputs.
"""

from __future__ import annotations
from .openapi_adapter import CanonicalBackendSpecification, OpenAPIContractParser

__all__ = ["CanonicalBackendSpecification", "OpenAPIContractParser"]
