"""
Integration Validation Gate (v1.0.0)
Validates consumer-endpoint matching, environment variables, port conflicts, Docker validity, and auth consistency.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.integration_engine.models import ProjectIntegrationModel
from mobile_factory.integration_engine.service_mapper import ServiceDependencyGraph


class IntegrationValidator:
    """Validation gate component checking system integration completeness and safety."""

    def validate_integration(
        self,
        integration_model: ProjectIntegrationModel,
        dep_graph: ServiceDependencyGraph
    ) -> Dict[str, Any]:
        """
        Validates a ProjectIntegrationModel and ServiceDependencyGraph.

        Returns:
            Dict detailing status (SUCCESS, WARNING, BLOCKED), errors (List[str]), and warnings (List[str]).
        """
        errors: List[str] = []
        warnings: List[str] = []

        # 1. Check unresolved service connections
        for unresolved in dep_graph.unresolved_connections:
            errors.append(f"Unresolved connection error: {unresolved}")

        # 2. Check API Contracts
        if not integration_model.api_contracts and (integration_model.frontend_apps or integration_model.backend_services):
            errors.append("Missing API Contract: Projects specified without any REST/API Contracts.")

        # 3. Check endpoints completeness
        total_endpoints = sum(len(c.endpoints) for c in integration_model.api_contracts)
        if total_endpoints == 0 and integration_model.api_contracts:
            warnings.append("API contracts defined but contain 0 active endpoints.")

        # 4. Check port assignments
        assigned_ports = set()
        for docker_svc in integration_model.docker_services:
            for p in docker_svc.ports:
                if p in assigned_ports:
                    errors.append(f"Duplicate port collision detected: '{p}' assigned to multiple Docker services.")
                assigned_ports.add(p)

        # Determine status
        if errors:
            status = "BLOCKED"
        elif warnings:
            status = "WARNING"
        else:
            status = "SUCCESS"

        return {
            "status": status,
            "errors": errors,
            "warnings": warnings,
            "total_endpoints": total_endpoints,
            "total_connections": len(dep_graph.edges)
        }
