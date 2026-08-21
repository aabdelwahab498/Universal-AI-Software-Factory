"""
Integration Report Builder (v1.0.0)
Synthesizes generated connectors, endpoints, connections, and validation status into IntegrationReports.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.integration_engine.models import IntegrationReport, ProjectIntegrationModel
from mobile_factory.integration_engine.service_mapper import ServiceDependencyGraph


class IntegrationReportBuilder:
    """Report builder compiling cross-platform integration reports."""

    def build_report(
        self,
        project_name: str,
        status: str,
        dep_graph: ServiceDependencyGraph,
        generated_connectors: List[str],
        validation_errors: List[str]
    ) -> IntegrationReport:
        """
        Compiles an IntegrationReport.

        Returns:
            IntegrationReport master report.
        """
        return IntegrationReport(
            project_name=project_name,
            status=status,
            total_endpoints=len(dep_graph.edges),
            total_connections=len(dep_graph.edges),
            generated_connectors=generated_connectors,
            validation_errors=validation_errors
        )
