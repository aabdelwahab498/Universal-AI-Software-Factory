"""
Technology Selection Engine (v1.0.0)
Selects and justifies technology choices across Frontend, Backend, Database, Messaging,
Storage, Authentication, Caching, and Search.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.architecture_engine.models import RequirementSpec, TechStackDecision


class TechnologySelector:
    """
    Autonomous technology stack selection engine.
    """

    def select_technology_stack(self, spec: RequirementSpec) -> List[TechStackDecision]:
        """
        Determines the optimal tech stack across all categories.

        Returns:
            List of TechStackDecision objects.
        """
        decisions: List[TechStackDecision] = []
        domain_type = spec.domain_type.upper()

        # 1. Frontend Selection
        decisions.append(TechStackDecision(
            category="FRONTEND_MOBILE",
            selected_technology="Flutter (Dart 3.x)",
            reasoning="Provides cross-platform native performance for iOS, Android, Desktop, and Web from a single codebase.",
            alternatives=["React Native", "Swift / Kotlin Native"],
            compatibility_score=100.0
        ))
        decisions.append(TechStackDecision(
            category="FRONTEND_WEB",
            selected_technology="React + TypeScript (Vite)",
            reasoning="Provides rich component ecosystem, high web performance, typed contracts, and rapid UI development.",
            alternatives=["Next.js", "Vue.js", "Angular"],
            compatibility_score=100.0
        ))

        # 2. Backend Selection
        decisions.append(TechStackDecision(
            category="BACKEND_CORE",
            selected_technology="ASP.NET Core (net8.0 C#)",
            reasoning="Provides enterprise-grade performance, strict typing, native dependency injection, and EF Core integration.",
            alternatives=["Node.js (NestJS)", "Java Spring Boot", "Go"],
            compatibility_score=100.0
        ))
        decisions.append(TechStackDecision(
            category="BACKEND_AI_SERVICE",
            selected_technology="Python FastAPI (Async Pydantic v2)",
            reasoning="Provides native async Python AI model execution, low API overhead, and automatic OpenAPI spec generation.",
            alternatives=["Flask", "Django REST Framework"],
            compatibility_score=100.0
        ))

        # 3. Database Selection
        db_tech = "PostgreSQL 15+" if domain_type != "ENTERPRISE" else "PostgreSQL + SQL Server"
        decisions.append(TechStackDecision(
            category="DATABASE_RELATIONAL",
            selected_technology=db_tech,
            reasoning="Provides ACID compliance, JSONB document querying, rich index types, and rock-solid reliability.",
            alternatives=["MySQL", "Oracle Database"],
            compatibility_score=100.0
        ))

        # 4. Messaging & Caching
        messaging_tech = "Apache Kafka" if domain_type in ["MICROSERVICES", "ENTERPRISE"] else "RabbitMQ"
        decisions.append(TechStackDecision(
            category="MESSAGING_EVENT_BUS",
            selected_technology=messaging_tech,
            reasoning="Provides high-throughput distributed message streaming and reliable dead-letter queue handling.",
            alternatives=["AWS SQS / SNS", "NATS"],
            compatibility_score=100.0
        ))

        decisions.append(TechStackDecision(
            category="CACHING_MEMORY",
            selected_technology="Redis 7.x",
            reasoning="Provides sub-millisecond in-memory caching, distributed session storage, and rate-limiting data structures.",
            alternatives=["Memcached", "Dragonfly"],
            compatibility_score=100.0
        ))

        # 5. Storage, Auth, Search
        decisions.append(TechStackDecision(
            category="STORAGE_OBJECT",
            selected_technology="AWS S3 / MinIO",
            reasoning="Provides S3-compliant distributed object storage for media assets, documents, and backups.",
            alternatives=["Azure Blob Storage", "Google Cloud Storage"],
            compatibility_score=100.0
        ))

        decisions.append(TechStackDecision(
            category="AUTHENTICATION",
            selected_technology="OAuth2 + OpenID Connect (JWT Bearer)",
            reasoning="Provides secure, stateless, role-based token authentication across web and mobile clients.",
            alternatives=["IdentityServer4", "Keycloak", "Auth0"],
            compatibility_score=100.0
        ))

        decisions.append(TechStackDecision(
            category="SEARCH_ENGINE",
            selected_technology="OpenSearch / Elasticsearch",
            reasoning="Provides full-text search, multi-field filtering, and log analytics indexing.",
            alternatives=["Meilisearch", "Algolia"],
            compatibility_score=100.0
        ))

        return decisions
