"""
Service Mapping Intelligence Engine (v1.0.0)
Maps Flutter, React, ASP.NET Core, and FastAPI services into a ServiceDependencyGraph.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List
from mobile_factory.integration_engine.models import APIContract, IntegrationConnection


@dataclass
class ServiceDependencyGraph:
    """Represents mapped service dependencies and unresolved connection endpoints."""
    nodes: List[str] = field(default_factory=list)
    edges: List[IntegrationConnection] = field(default_factory=list)
    unresolved_connections: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes dependency graph to dictionary."""
        return {
            "nodes": self.nodes,
            "edges_count": len(self.edges),
            "edges": [e.to_dict() for e in self.edges],
            "unresolved_connections": self.unresolved_connections
        }


class ServiceMapper:
    """Mapper mapping frontend API clients to backend controllers and AI agent services."""

    def map_services(
        self,
        frontend_apps: List[str],
        backend_services: List[str],
        ai_services: List[str],
        contracts: List[APIContract]
    ) -> ServiceDependencyGraph:
        """
        Maps service relationships and constructs a ServiceDependencyGraph.

        Returns:
            ServiceDependencyGraph detailing nodes, edges, and unresolved connections.
        """
        nodes: List[str] = []
        edges: List[IntegrationConnection] = []
        unresolved: List[str] = []

        nodes.extend(frontend_apps)
        nodes.extend(backend_services)
        nodes.extend(ai_services)

        # 1. Map Frontend -> Backend REST Connections
        for fe in frontend_apps:
            if backend_services:
                for contract in contracts:
                    edges.append(IntegrationConnection(
                        source_service=fe,
                        target_service=backend_services[0],
                        connection_type="REST_HTTP",
                        endpoint_url=contract.base_path
                    ))

        # 2. Map Frontend / Backend -> FastAPI AI Connections
        for ai in ai_services:
            if backend_services:
                edges.append(IntegrationConnection(
                    source_service=backend_services[0],
                    target_service=ai,
                    connection_type="AGENT_RPC",
                    endpoint_url="/api/v1/ai/chat"
                ))
            elif frontend_apps:
                edges.append(IntegrationConnection(
                    source_service=frontend_apps[0],
                    target_service=ai,
                    connection_type="REST_HTTP",
                    endpoint_url="/api/v1/ai/chat"
                ))

        # 3. Standalone Client mapping (when frontend only)
        if not backend_services and not ai_services and frontend_apps:
            for fe in frontend_apps:
                for contract in contracts:
                    edges.append(IntegrationConnection(
                        source_service=fe,
                        target_service="EXTERNAL_API_SERVICE",
                        connection_type="REST_HTTP",
                        endpoint_url=contract.base_path
                    ))

        return ServiceDependencyGraph(
            nodes=sorted(list(set(nodes))),
            edges=edges,
            unresolved_connections=unresolved
        )
