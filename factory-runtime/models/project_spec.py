"""
Canonical Full-Stack Project Specification Model (v1.0.0)
Technology-neutral intent model for multi-platform full-stack applications.
Sits strictly ABOVE factories and orchestrators.
"""

from __future__ import annotations
import json
import re
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Set


# Forbidden Secret Patterns (Regex)
SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9\-\._~\+\/]{16,}", re.IGNORECASE),
    re.compile(r"sk-[A-Za-z0-9]{20,}", re.IGNORECASE),
    re.compile(r"eyJ[A-Za-z0-9\-_=]+\.eyJ[A-Za-z0-9\-_=]+\.[A-Za-z0-9\-_=]+"),  # JWT token
    re.compile(r"password\s*=\s*['\"][^\s'\";]{8,}['\"]", re.IGNORECASE),
    re.compile(r"postgres(?:ql)?://[^:]+:[^@]+@", re.IGNORECASE),
    re.compile(r"Server\s*=.*Password\s*=\s*[^;]+", re.IGNORECASE),
    re.compile(r"-----BEGIN\s+(?:RSA\s+)?PRIVATE\s+KEY-----", re.IGNORECASE),
]


def _check_string_for_secrets(value: str, context_path: str = "") -> None:
    """Audit string value for raw secret patterns."""
    if not isinstance(value, str):
        return
    for pattern in SECRET_PATTERNS:
        if pattern.search(value):
            raise ValueError(
                f"Forbidden raw secret or credential pattern detected at '{context_path}'. "
                f"Use structural references like '${{ENV_VAR}}' instead."
            )


def _audit_obj_for_secrets(obj: Any, path: str = "root") -> None:
    """Recursively scan dict/list/dataclass/str for secret values."""
    if isinstance(obj, str):
        _check_string_for_secrets(obj, path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _audit_obj_for_secrets(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple, set)):
        for idx, item in enumerate(obj):
            _audit_obj_for_secrets(item, f"{path}[{idx}]")
    elif hasattr(obj, "__dict__"):
        for k, v in vars(obj).items():
            _audit_obj_for_secrets(v, f"{path}.{k}")


@dataclass
class DomainEntityField:
    """Represents an entity field definition."""
    field_name: str
    field_type: str  # string, int, double, bool, datetime, uuid
    is_required: bool = True
    is_primary_key: bool = False
    description: str = ""

    def validate(self) -> None:
        if not self.field_name or not self.field_name.strip():
            raise ValueError("Field name cannot be empty.")
        if not self.field_type or not self.field_type.strip():
            raise ValueError(f"Field type for '{self.field_name}' cannot be empty.")
        _audit_obj_for_secrets(self.field_name, "field_name")
        _audit_obj_for_secrets(self.description, "field_description")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "description": self.description,
            "field_name": self.field_name,
            "field_type": self.field_type,
            "is_primary_key": self.is_primary_key,
            "is_required": self.is_required,
        }


@dataclass
class DomainEntityRelationship:
    """Represents a relationship between domain entities."""
    from_entity: str
    to_entity: str
    relationship_type: str  # one_to_one, one_to_many, many_to_many
    foreign_key: str = ""

    def validate(self) -> None:
        if not self.from_entity or not self.from_entity.strip():
            raise ValueError("Relationship from_entity cannot be empty.")
        if not self.to_entity or not self.to_entity.strip():
            raise ValueError("Relationship to_entity cannot be empty.")
        valid_types = {"one_to_one", "one_to_many", "many_to_many", "1:1", "1:N", "N:M"}
        if self.relationship_type not in valid_types:
            raise ValueError(f"Invalid relationship type '{self.relationship_type}'. Must be one of {sorted(valid_types)}.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "foreign_key": self.foreign_key,
            "from_entity": self.from_entity,
            "relationship_type": self.relationship_type,
            "to_entity": self.to_entity,
        }


@dataclass
class DomainEntity:
    """Represents a domain entity in the specification."""
    entity_name: str
    fields: List[DomainEntityField] = field(default_factory=list)
    relationships: List[Dict[str, str]] = field(default_factory=list)
    description: str = ""

    def validate(self) -> None:
        if not self.entity_name or not self.entity_name.strip():
            raise ValueError("Entity name cannot be empty.")
        _audit_obj_for_secrets(self.entity_name, "entity_name")
        _audit_obj_for_secrets(self.description, "entity_description")

        seen_fields: Set[str] = set()
        for f in self.fields:
            f.validate()
            fname_lower = f.field_name.lower()
            if fname_lower in seen_fields:
                raise ValueError(f"Duplicate field name '{f.field_name}' in entity '{self.entity_name}'.")
            seen_fields.add(fname_lower)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "description": self.description,
            "entity_name": self.entity_name,
            "fields": [f.to_dict() for f in self.fields],
            "relationships": self.relationships,
        }


@dataclass
class DomainSpecification:
    """Encapsulates all domain entities and relationships."""
    entities: List[DomainEntity] = field(default_factory=list)
    relationships: List[DomainEntityRelationship] = field(default_factory=list)

    def validate(self) -> None:
        seen_entities: Set[str] = set()
        for entity in self.entities:
            entity.validate()
            ename_lower = entity.entity_name.lower()
            if ename_lower in seen_entities:
                raise ValueError(f"Duplicate entity name '{entity.entity_name}' in domain specification.")
            seen_entities.add(ename_lower)

        entity_names_set = {e.entity_name.lower() for e in self.entities}
        for rel in self.relationships:
            rel.validate()
            if rel.from_entity.lower() not in entity_names_set:
                raise ValueError(f"Invalid relationship reference: from_entity '{rel.from_entity}' does not exist in domain entities.")
            if rel.to_entity.lower() not in entity_names_set:
                raise ValueError(f"Invalid relationship reference: to_entity '{rel.to_entity}' does not exist in domain entities.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entities": [e.to_dict() for e in self.entities],
            "relationships": [r.to_dict() for r in self.relationships],
        }


@dataclass
class ClientSpecification:
    """Specification for client/frontend target."""
    platform: str = "web"              # mobile | web | desktop
    framework: str = "react"            # flutter | react
    language: str = "typescript"        # dart | typescript
    api_client_strategy: str = "axios" # axios | dio | fetch
    state_management: str = "zustand"  # provider | redux | zustand

    def validate(self) -> None:
        valid_platforms = {"mobile", "web", "desktop"}
        valid_frameworks = {"flutter", "react"}
        valid_languages = {"dart", "typescript"}
        valid_strategies = {"axios", "dio", "fetch"}
        valid_states = {"provider", "redux", "zustand"}

        if self.platform not in valid_platforms:
            raise ValueError(f"Unsupported client platform '{self.platform}'. Must be one of {sorted(valid_platforms)}.")
        if self.framework not in valid_frameworks:
            raise ValueError(f"Unsupported client framework '{self.framework}'. Must be one of {sorted(valid_frameworks)}.")
        if self.language not in valid_languages:
            raise ValueError(f"Unsupported client language '{self.language}'. Must be one of {sorted(valid_languages)}.")
        if self.api_client_strategy not in valid_strategies:
            raise ValueError(f"Unsupported client API strategy '{self.api_client_strategy}'. Must be one of {sorted(valid_strategies)}.")
        if self.state_management not in valid_states:
            raise ValueError(f"Unsupported client state management '{self.state_management}'. Must be one of {sorted(valid_states)}.")

        # Compatibility rules
        if self.framework == "flutter":
            if self.language != "dart":
                raise ValueError(f"Invalid client combination: flutter framework requires language 'dart', got '{self.language}'.")
            if self.api_client_strategy not in {"dio", "fetch"}:
                raise ValueError(f"Invalid client combination: flutter framework does not support API client strategy '{self.api_client_strategy}'.")
            if self.state_management not in {"provider"}:
                raise ValueError(f"Invalid client combination: flutter framework does not support state management '{self.state_management}'.")

        if self.framework == "react":
            if self.language != "typescript":
                raise ValueError(f"Invalid client combination: react framework requires language 'typescript', got '{self.language}'.")
            if self.api_client_strategy not in {"axios", "fetch"}:
                raise ValueError(f"Invalid client combination: react framework does not support API client strategy '{self.api_client_strategy}'.")
            if self.state_management not in {"redux", "zustand"}:
                raise ValueError(f"Invalid client combination: react framework does not support state management '{self.state_management}'.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "api_client_strategy": self.api_client_strategy,
            "framework": self.framework,
            "language": self.language,
            "platform": self.platform,
            "state_management": self.state_management,
        }


@dataclass
class BackendSpecification:
    """Specification for backend target."""
    language: str = "python"           # csharp | python
    framework: str = "fastapi"         # aspnet_core | fastapi
    runtime_version: str = "python3.11"# net8.0 | python3.11

    def validate(self) -> None:
        valid_languages = {"csharp", "python"}
        valid_frameworks = {"aspnet_core", "fastapi"}

        if self.language not in valid_languages:
            raise ValueError(f"Unsupported backend language '{self.language}'. Must be one of {sorted(valid_languages)}.")
        if self.framework not in valid_frameworks:
            raise ValueError(f"Unsupported backend framework '{self.framework}'. Must be one of {sorted(valid_frameworks)}.")

        if self.language == "csharp":
            if self.framework != "aspnet_core":
                raise ValueError(f"Invalid backend combination: csharp language requires framework 'aspnet_core', got '{self.framework}'.")
            if self.runtime_version not in {"net8.0", "net8", "net9.0"}:
                raise ValueError(f"Unsupported runtime_version '{self.runtime_version}' for csharp/aspnet_core.")

        if self.language == "python":
            if self.framework != "fastapi":
                raise ValueError(f"Invalid backend combination: python language requires framework 'fastapi', got '{self.framework}'.")
            if self.runtime_version not in {"python3.11", "python3.12", "python3.10", "3.11"}:
                raise ValueError(f"Unsupported runtime_version '{self.runtime_version}' for python/fastapi.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "framework": self.framework,
            "language": self.language,
            "runtime_version": self.runtime_version,
        }


@dataclass
class DatabaseSpecification:
    """Specification for database engine & schema strategy."""
    engine: str = "postgresql"                  # postgresql | sqlserver
    migration_strategy: str = "alembic"         # ef_core_migrations | alembic | ddl_scripts

    def validate(self) -> None:
        valid_engines = {"postgresql", "sqlserver"}
        valid_strategies = {"ef_core_migrations", "alembic", "ddl_scripts"}

        if self.engine not in valid_engines:
            raise ValueError(f"Unsupported database engine '{self.engine}'. Must be one of {sorted(valid_engines)}.")
        if self.migration_strategy not in valid_strategies:
            raise ValueError(f"Unsupported migration_strategy '{self.migration_strategy}'. Must be one of {sorted(valid_strategies)}.")

        if self.engine == "sqlserver" and self.migration_strategy == "alembic":
            raise ValueError("Invalid database combination: sqlserver engine does not support migration_strategy 'alembic'.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "engine": self.engine,
            "migration_strategy": self.migration_strategy,
        }


@dataclass
class AuthSpecification:
    """Specification for structural auth requirements."""
    enabled: bool = False
    type: str = "jwt"                          # jwt | oauth2 | session
    header_name: str = "Authorization"

    def validate(self) -> None:
        valid_types = {"jwt", "oauth2", "session"}
        if self.type not in valid_types:
            raise ValueError(f"Unsupported auth type '{self.type}'. Must be one of {sorted(valid_types)}.")
        _audit_obj_for_secrets(self.header_name, "auth.header_name")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "header_name": self.header_name,
            "type": self.type,
        }


@dataclass
class AISpecification:
    """Specification for AI capability requirements."""
    enabled: bool = False
    capabilities: List[str] = field(default_factory=list)
    provider: str = "gemini"
    model_family: str = "gemini-1.5-pro"

    def validate(self) -> None:
        _audit_obj_for_secrets(self.provider, "ai.provider")
        _audit_obj_for_secrets(self.model_family, "ai.model_family")
        for cap in self.capabilities:
            _audit_obj_for_secrets(cap, "ai.capability")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "capabilities": sorted(self.capabilities),
            "enabled": self.enabled,
            "model_family": self.model_family,
            "provider": self.provider,
        }


@dataclass
class InfrastructureSpecification:
    """Specification for infrastructure services."""
    cache_provider: Optional[str] = None       # redis | memcached | None
    object_storage: Optional[str] = None       # s3 | gcs | None
    messaging_provider: Optional[str] = None   # rabbitmq | kafka | None

    def validate(self) -> None:
        if self.cache_provider:
            _audit_obj_for_secrets(self.cache_provider, "infra.cache_provider")
        if self.object_storage:
            _audit_obj_for_secrets(self.object_storage, "infra.object_storage")
        if self.messaging_provider:
            _audit_obj_for_secrets(self.messaging_provider, "infra.messaging_provider")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "cache_provider": self.cache_provider,
            "messaging_provider": self.messaging_provider,
            "object_storage": self.object_storage,
        }


@dataclass
class DeploymentSpecification:
    """Specification for target deployment topology."""
    target: str = "docker_compose"             # docker_compose | local | kubernetes
    ports: Dict[str, int] = field(default_factory=lambda: {"api": 8000, "db": 5432})

    def validate(self) -> None:
        valid_targets = {"docker_compose", "local", "kubernetes"}
        if self.target not in valid_targets:
            raise ValueError(f"Unsupported deployment target '{self.target}'. Must be one of {sorted(valid_targets)}.")
        for k, v in self.ports.items():
            if not isinstance(v, int) or v <= 0 or v > 65535:
                raise ValueError(f"Invalid port number '{v}' for service '{k}'. Must be between 1 and 65535.")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ports": {k: self.ports[k] for k in sorted(self.ports.keys())},
            "target": self.target,
        }


@dataclass
class GenerationPolicy:
    """Policy governing factory code generation behavior."""
    deterministic: bool = True
    overwrite: bool = True
    strict_mode: bool = True

    def validate(self) -> None:
        pass

    def to_dict(self) -> Dict[str, Any]:
        return {
            "deterministic": self.deterministic,
            "overwrite": self.overwrite,
            "strict_mode": self.strict_mode,
        }


@dataclass
class FullStackProjectSpecification:
    """
    Canonical technology-neutral project specification model.
    Sits strictly ABOVE factories and orchestrators.
    """
    project_name: str
    description: str = ""
    spec_version: str = "1.0.0"
    factory_version: str = "0.20.18"
    domain: DomainSpecification = field(default_factory=DomainSpecification)
    clients: List[ClientSpecification] = field(default_factory=lambda: [ClientSpecification()])
    backend: BackendSpecification = field(default_factory=BackendSpecification)
    database: DatabaseSpecification = field(default_factory=DatabaseSpecification)
    auth: AuthSpecification = field(default_factory=AuthSpecification)
    ai: AISpecification = field(default_factory=AISpecification)
    infrastructure: InfrastructureSpecification = field(default_factory=InfrastructureSpecification)
    deployment: DeploymentSpecification = field(default_factory=DeploymentSpecification)
    generation_policy: GenerationPolicy = field(default_factory=GenerationPolicy)

    def validate(self) -> None:
        if not self.project_name or not self.project_name.strip():
            raise ValueError("project_name cannot be empty.")
        if not self.spec_version or not self.spec_version.strip():
            raise ValueError("spec_version cannot be empty.")

        _audit_obj_for_secrets(self.project_name, "project_name")
        _audit_obj_for_secrets(self.description, "description")

        self.domain.validate()
        for client in self.clients:
            client.validate()
        self.backend.validate()
        self.database.validate()
        self.auth.validate()
        self.ai.validate()
        self.infrastructure.validate()
        self.deployment.validate()
        self.generation_policy.validate()

        # Audit entire dataclass dict representation for secrets
        _audit_obj_for_secrets(self.to_dict(), "FullStackProjectSpecification")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ai": self.ai.to_dict(),
            "auth": self.auth.to_dict(),
            "backend": self.backend.to_dict(),
            "clients": [c.to_dict() for c in self.clients],
            "database": self.database.to_dict(),
            "deployment": self.deployment.to_dict(),
            "description": self.description,
            "domain": self.domain.to_dict(),
            "factory_version": self.factory_version,
            "generation_policy": self.generation_policy.to_dict(),
            "infrastructure": self.infrastructure.to_dict(),
            "project_name": self.project_name,
            "spec_version": self.spec_version,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)

    def __repr__(self) -> str:
        return f"<FullStackProjectSpecification project_name='{self.project_name}' spec_version='{self.spec_version}'>"

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> FullStackProjectSpecification:
        """Constructs and validates a FullStackProjectSpecification from a dictionary."""
        if not isinstance(data, dict):
            raise ValueError("Input data must be a dictionary.")

        _audit_obj_for_secrets(data, "from_dict_input")

        project_name = data.get("project_name", "")
        description = data.get("description", "")
        spec_version = data.get("spec_version", "1.0.0")
        factory_version = data.get("factory_version", "0.20.18")

        # Domain
        domain_data = data.get("domain", {})
        entities = []
        for edata in domain_data.get("entities", []):
            fields = [
                DomainEntityField(
                    field_name=fdata["field_name"],
                    field_type=fdata["field_type"],
                    is_required=fdata.get("is_required", True),
                    is_primary_key=fdata.get("is_primary_key", False),
                    description=fdata.get("description", "")
                ) for fdata in edata.get("fields", [])
            ]
            entities.append(
                DomainEntity(
                    entity_name=edata["entity_name"],
                    fields=fields,
                    relationships=edata.get("relationships", []),
                    description=edata.get("description", "")
                )
            )
        relationships = [
            DomainEntityRelationship(
                from_entity=rdata["from_entity"],
                to_entity=rdata["to_entity"],
                relationship_type=rdata["relationship_type"],
                foreign_key=rdata.get("foreign_key", "")
            ) for rdata in domain_data.get("relationships", [])
        ]
        domain_spec = DomainSpecification(entities=entities, relationships=relationships)

        # Clients
        clients = [
            ClientSpecification(
                platform=cdata.get("platform", "web"),
                framework=cdata.get("framework", "react"),
                language=cdata.get("language", "typescript"),
                api_client_strategy=cdata.get("api_client_strategy", "axios"),
                state_management=cdata.get("state_management", "zustand")
            ) for cdata in data.get("clients", [{}])
        ]

        # Backend
        bdata = data.get("backend", {})
        backend_spec = BackendSpecification(
            language=bdata.get("language", "python"),
            framework=bdata.get("framework", "fastapi"),
            runtime_version=bdata.get("runtime_version", "python3.11")
        )

        # Database
        dbdata = data.get("database", {})
        database_spec = DatabaseSpecification(
            engine=dbdata.get("engine", "postgresql"),
            migration_strategy=dbdata.get("migration_strategy", "alembic")
        )

        # Auth
        adata = data.get("auth", {})
        auth_spec = AuthSpecification(
            enabled=adata.get("enabled", False),
            type=adata.get("type", "jwt"),
            header_name=adata.get("header_name", "Authorization")
        )

        # AI
        aidata = data.get("ai", {})
        ai_spec = AISpecification(
            enabled=aidata.get("enabled", False),
            capabilities=aidata.get("capabilities", []),
            provider=aidata.get("provider", "gemini"),
            model_family=aidata.get("model_family", "gemini-1.5-pro")
        )

        # Infrastructure
        idata = data.get("infrastructure", {})
        infra_spec = InfrastructureSpecification(
            cache_provider=idata.get("cache_provider"),
            object_storage=idata.get("object_storage"),
            messaging_provider=idata.get("messaging_provider")
        )

        # Deployment
        depdata = data.get("deployment", {})
        deployment_spec = DeploymentSpecification(
            target=depdata.get("target", "docker_compose"),
            ports=depdata.get("ports", {"api": 8000, "db": 5432})
        )

        # Policy
        pdata = data.get("generation_policy", {})
        policy = GenerationPolicy(
            deterministic=pdata.get("deterministic", True),
            overwrite=pdata.get("overwrite", True),
            strict_mode=pdata.get("strict_mode", True)
        )

        spec = cls(
            project_name=project_name,
            description=description,
            spec_version=spec_version,
            factory_version=factory_version,
            domain=domain_spec,
            clients=clients,
            backend=backend_spec,
            database=database_spec,
            auth=auth_spec,
            ai=ai_spec,
            infrastructure=infra_spec,
            deployment=deployment_spec,
            generation_policy=policy
        )

        spec.validate()
        return spec
