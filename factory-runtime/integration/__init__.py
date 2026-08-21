"""
Factory Runtime Integration Package (v1.0.0)
Provides orchestration and integration boundaries across contract parsers and backend factories.
"""

from __future__ import annotations
from .contract_integrator import ContractBackendIntegrator, ContractIntegrationResult

__all__ = ["ContractBackendIntegrator", "ContractIntegrationResult"]
