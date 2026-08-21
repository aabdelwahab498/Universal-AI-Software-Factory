from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .technology_selector import TechnologySelector, TechnologyStackSelection

@dataclass
class ArchitectureBlueprint:
    system_name: str
    pattern: str  # Modular Monolith, Microservices, Serverless
    stack: TechnologyStackSelection
    service_boundaries: List[str] = field(default_factory=list)
    infrastructure_design: Dict[str, Any] = field(default_factory=dict)
    security_architecture: Dict[str, Any] = field(default_factory=dict)

class ArchitectureGenerator:
    """
    Generates system architecture blueprints, service boundaries, and security architecture.
    """
    def __init__(self, tech_selector: Optional[TechnologySelector] = None):
        self.tech_selector = tech_selector or TechnologySelector()

    def generate_architecture(
        self,
        system_name: str,
        domain_type: str = "web_enterprise",
        preferred_pattern: str = "Modular Monolith"
    ) -> ArchitectureBlueprint:
        stack = self.tech_selector.select_technology_stack(domain_type=domain_type)

        boundaries = [
            "API Gateway & Router Service",
            "Identity & Authentication Service",
            "Core Domain Business Service",
            "Data Persistence & Cache Layer"
        ]

        infra = {
            "containerization": "Docker",
            "orchestration": "Kubernetes / Cloud Run",
            "database_cluster": "Managed PostgreSQL Instance",
            "ci_cd": "GitHub Actions / GCP Cloud Build"
        }

        sec = {
            "authentication": "OAuth2 / OpenID Connect + JWT",
            "encryption_at_rest": "AES-256",
            "encryption_in_transit": "TLS 1.3",
            "secrets_management": "Google Cloud Secret Manager / HashiCorp Vault"
        }

        return ArchitectureBlueprint(
            system_name=system_name,
            pattern=preferred_pattern,
            stack=stack,
            service_boundaries=boundaries,
            infrastructure_design=infra,
            security_architecture=sec
        )
