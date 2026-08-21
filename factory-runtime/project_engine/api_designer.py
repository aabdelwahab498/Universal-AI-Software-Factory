from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class APIEndpoint:
    path: str
    method: str  # GET, POST, PUT, DELETE
    summary: str
    request_dto: Optional[str] = None
    response_dto: Optional[str] = None

@dataclass
class APISpecification:
    title: str
    version: str
    protocol: str  # REST, GraphQL, gRPC
    endpoints: List[APIEndpoint] = field(default_factory=list)

class APIDesigner:
    """
    Generates API endpoint contracts, OpenAPI schemas, and DTO definitions.
    """
    def design_api(self, title: str = "Factory API Specification", protocol: str = "REST") -> APISpecification:
        endpoints = [
            APIEndpoint(path="/api/v1/auth/login", method="POST", summary="Authenticate user", request_dto="LoginRequest", response_dto="AuthResponse"),
            APIEndpoint(path="/api/v1/projects", method="GET", summary="List user projects", response_dto="ProjectListResponse"),
            APIEndpoint(path="/api/v1/projects", method="POST", summary="Create new project", request_dto="CreateProjectRequest", response_dto="ProjectResponse")
        ]

        return APISpecification(
            title=title,
            version="1.0.0",
            protocol=protocol,
            endpoints=endpoints
        )
