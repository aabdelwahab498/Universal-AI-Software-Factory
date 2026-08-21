from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class TechnologyStackSelection:
    backend: str
    frontend: str
    database: str
    cache: str
    cloud_provider: str
    rationale: Dict[str, str] = field(default_factory=dict)

class TechnologySelector:
    """
    Evaluates project requirements and selects the optimal technology stack across Backend, Frontend, Database, Cache, and Cloud.
    """
    def select_technology_stack(
        self,
        domain_type: str = "web_enterprise",  # web_enterprise, mobile, real_time, data_ai
        scaling_need: str = "HIGH",
        preferred_cloud: str = "GCP"
    ) -> TechnologyStackSelection:
        if domain_type == "mobile":
            backend = "Node.js (TypeScript)"
            frontend = "Flutter"
            database = "PostgreSQL"
            cache = "Redis"
        elif domain_type == "data_ai":
            backend = "Python (FastAPI / PyTorch)"
            frontend = "React"
            database = "PostgreSQL"
            cache = "Redis"
        elif domain_type == "enterprise_dotnet":
            backend = ".NET 8 Web API"
            frontend = "React"
            database = "SQL Server"
            cache = "Redis"
        else:
            # Default Web Enterprise
            backend = "Python (FastAPI) / Node.js"
            frontend = "React"
            database = "PostgreSQL"
            cache = "Redis"

        rationale = {
            "backend": f"Chosen '{backend}' for high throughput and modularity.",
            "frontend": f"Chosen '{frontend}' for component reusability and fast rendering.",
            "database": f"Chosen '{database}' for ACID compliance and structured relational queries.",
            "cloud_provider": f"Chosen '{preferred_cloud}' for managed Kubernetes, serverless scaling, and CI/CD integration."
        }

        return TechnologyStackSelection(
            backend=backend,
            frontend=frontend,
            database=database,
            cache=cache,
            cloud_provider=preferred_cloud,
            rationale=rationale
        )
