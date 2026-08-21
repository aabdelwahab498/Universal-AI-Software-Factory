"""
Project Integration Domain Models (v1.0.0)
Defines ServiceEndpoint, APIContract, IntegrationConnection, EnvironmentVariable, DockerServiceDefinition, ProjectIntegrationModel, and IntegrationReport.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class ServiceEndpoint:
    """Represents a REST or gRPC service endpoint definition."""
    path: str
    http_method: str  # GET, POST, PUT, DELETE, PATCH
    request_dto: str = ""
    response_dto: str = ""
    auth_required: bool = True
    description: str = ""
    endpoint_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes service endpoint to dictionary."""
        return {
            "endpoint_id": self.endpoint_id,
            "path": self.path,
            "http_method": self.http_method,
            "request_dto": self.request_dto,
            "response_dto": self.response_dto,
            "auth_required": self.auth_required,
            "description": self.description
        }


@dataclass
class APIContract:
    """Represents an entity API contract containing endpoints and schemas."""
    entity_name: str
    base_path: str
    endpoints: List[ServiceEndpoint] = field(default_factory=list)
    version: str = "v1"
    contract_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes API contract to dictionary."""
        return {
            "contract_id": self.contract_id,
            "entity_name": self.entity_name,
            "base_path": self.base_path,
            "version": self.version,
            "endpoints_count": len(self.endpoints),
            "endpoints": [e.to_dict() for e in self.endpoints]
        }


@dataclass
class IntegrationConnection:
    """Represents an integrated link connecting frontend/mobile to backend/AI services."""
    source_service: str
    target_service: str
    connection_type: str  # REST_HTTP, WEBSOCKET, GRPC, AGENT_RPC
    endpoint_url: str
    connection_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes integration connection to dictionary."""
        return {
            "connection_id": self.connection_id,
            "source_service": self.source_service,
            "target_service": self.target_service,
            "connection_type": self.connection_type,
            "endpoint_url": self.endpoint_url
        }


@dataclass
class EnvironmentVariable:
    """Represents an environment configuration variable key-value pair."""
    key: str
    value: str
    description: str = ""
    is_secret: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Serializes environment variable to dictionary."""
        return {
            "key": self.key,
            "value": "***" if self.is_secret else self.value,
            "description": self.description,
            "is_secret": self.is_secret
        }


@dataclass
class DockerServiceDefinition:
    """Represents a Docker container service configuration within docker-compose."""
    service_name: str
    image: str
    ports: List[str] = field(default_factory=list)
    environment: Dict[str, str] = field(default_factory=dict)
    depends_on: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes Docker service definition to dictionary."""
        return {
            "service_name": self.service_name,
            "image": self.image,
            "ports": self.ports,
            "environment": self.environment,
            "depends_on": self.depends_on
        }


@dataclass
class ProjectIntegrationModel:
    """Master model representing connected cross-platform applications and infrastructure."""
    project_name: str
    frontend_apps: List[str] = field(default_factory=list)
    backend_services: List[str] = field(default_factory=list)
    ai_services: List[str] = field(default_factory=list)
    databases: List[str] = field(default_factory=list)
    api_contracts: List[APIContract] = field(default_factory=list)
    environment_variables: List[EnvironmentVariable] = field(default_factory=list)
    docker_services: List[DockerServiceDefinition] = field(default_factory=list)
    integration_status: str = "READY"  # READY, CONNECTED, WARNING, BLOCKED
    integration_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes project integration model to dictionary."""
        return {
            "integration_id": self.integration_id,
            "project_name": self.project_name,
            "frontend_apps": self.frontend_apps,
            "backend_services": self.backend_services,
            "ai_services": self.ai_services,
            "databases": self.databases,
            "api_contracts_count": len(self.api_contracts),
            "environment_variables_count": len(self.environment_variables),
            "docker_services_count": len(self.docker_services),
            "integration_status": self.integration_status
        }


@dataclass
class IntegrationReport:
    """Master report summarizing cross-project integration, API mapping, and validation results."""
    project_name: str
    status: str  # SUCCESS, WARNING, BLOCKED
    total_endpoints: int = 0
    total_connections: int = 0
    generated_connectors: List[str] = field(default_factory=list)
    validation_errors: List[str] = field(default_factory=list)
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes integration report to dictionary."""
        return {
            "report_id": self.report_id,
            "project_name": self.project_name,
            "status": self.status,
            "total_endpoints": self.total_endpoints,
            "total_connections": self.total_connections,
            "generated_connectors_count": len(self.generated_connectors),
            "generated_connectors": self.generated_connectors,
            "validation_errors": self.validation_errors,
            "timestamp": self.timestamp
        }
