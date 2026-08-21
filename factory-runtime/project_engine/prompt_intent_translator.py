"""
Prompt Intent Translator Engine (v1.0.0)
Translates natural-language business project briefs into validated, technology-neutral
FullStackProjectSpecification instances with explicit intent classification.
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Set

from models.project_spec import (
    FullStackProjectSpecification,
    DomainSpecification,
    DomainEntity,
    DomainEntityField,
    DomainEntityRelationship,
    ClientSpecification,
    BackendSpecification,
    DatabaseSpecification,
    AuthSpecification,
    AISpecification,
    InfrastructureSpecification,
    DeploymentSpecification,
    GenerationPolicy,
    SECRET_PATTERNS,
)
from .requirement_analyzer import RequirementAnalyzer, RequirementAnalysisReport


SUPPORTED_BACKENDS = {"python", "csharp", "fastapi", "aspnet_core", "aspnet", ".net"}
SUPPORTED_FRONTENDS = {"react", "flutter", "typescript", "dart"}
SUPPORTED_DATABASES = {"postgresql", "postgres", "sqlserver", "sql server", "mssql"}
UNSUPPORTED_TECH_PATTERNS = [
    (re.compile(r"\b(php|laravel|symfony)\b", re.IGNORECASE), "PHP / Laravel"),
    (re.compile(r"\b(ruby|rails|ruby on rails)\b", re.IGNORECASE), "Ruby on Rails"),
    (re.compile(r"\b(cobol|fortran|pascal)\b", re.IGNORECASE), "Legacy COBOL/Fortran"),
    (re.compile(r"\b(oracle|oracle_db|oracle database)\b", re.IGNORECASE), "Oracle Database"),
    (re.compile(r"\b(angular|vue|svelte)\b", re.IGNORECASE), "Angular / Vue / Svelte"),
]


@dataclass
class IntentClassification:
    """Classifies user requirements into required, optional, inferred, and unsupported categories."""
    required: List[str] = field(default_factory=list)
    optional: List[str] = field(default_factory=list)
    inferred: List[str] = field(default_factory=list)
    unsupported: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, List[str]]:
        return {
            "inferred": sorted(self.inferred),
            "optional": sorted(self.optional),
            "required": sorted(self.required),
            "unsupported": sorted(self.unsupported),
        }


@dataclass
class ProjectIntentResult:
    """Encapsulates the output of natural language brief translation."""
    spec: FullStackProjectSpecification
    classification: IntentClassification
    analysis_report: RequirementAnalysisReport
    is_valid: bool = True
    rejection_reason: Optional[str] = None


class PromptIntentTranslator:
    """
    AI-independent natural-language prompt intent translation pipeline.
    Parses user briefs into validated FullStackProjectSpecification intent models.
    """

    def __init__(self, analyzer: Optional[RequirementAnalyzer] = None):
        self.analyzer = analyzer or RequirementAnalyzer()

    def translate_brief(
        self,
        brief: str,
        project_name: Optional[str] = None
    ) -> ProjectIntentResult:
        """
        Translates a natural-language brief into a validated FullStackProjectSpecification.

        Args:
            brief: Natural-language project description.
            project_name: Optional explicit project name.

        Returns:
            ProjectIntentResult with validated specification and classification.
        """
        if not brief or not brief.strip():
            raise ValueError("Project brief cannot be empty.")

        trimmed_brief = brief.strip()
        if len(trimmed_brief) < 10:
            raise ValueError("Project brief is ambiguous or incomplete. Provide at least 10 characters describing the project.")

        # Secret audit on input brief
        for pattern in SECRET_PATTERNS:
            if pattern.search(trimmed_brief):
                raise ValueError("Forbidden raw secret or API key pattern detected in project brief. Remove credentials from prompt.")

        lower_brief = trimmed_brief.lower()

        # Check for unsupported technology requests
        unsupported_found: List[str] = []
        for pattern, tech_label in UNSUPPORTED_TECH_PATTERNS:
            if pattern.search(lower_brief):
                unsupported_found.append(tech_label)

        if unsupported_found:
            unsupported_str = ", ".join(unsupported_found)
            raise ValueError(
                f"Unsupported technology stack requested in brief: [{unsupported_str}]. "
                "Supported options: Backend (Python FastAPI, C# ASP.NET Core), Frontend (React TypeScript, Flutter Dart), Database (PostgreSQL, SQL Server)."
            )

        # Derive project name
        p_name = project_name or self._extract_project_name(trimmed_brief)
        analysis_report = self.analyzer.analyze_requirements(trimmed_brief, project_name=p_name)

        classification = IntentClassification()

        # Extract Backend
        backend_spec, be_req, be_inf = self._extract_backend_spec(lower_brief)
        classification.required.extend(be_req)
        classification.inferred.extend(be_inf)

        # Extract Frontend/Clients
        clients_spec, fe_req, fe_inf = self._extract_clients_spec(lower_brief)
        classification.required.extend(fe_req)
        classification.inferred.extend(fe_inf)

        # Extract Database
        db_spec, db_req, db_inf = self._extract_database_spec(lower_brief)
        classification.required.extend(db_req)
        classification.inferred.extend(db_inf)

        # Extract Auth
        auth_spec = AuthSpecification(enabled=True, type="jwt", header_name="Authorization")
        if "jwt" in lower_brief or "auth" in lower_brief or "login" in lower_brief or "rbac" in lower_brief:
            classification.required.append("Authentication (JWT)")
        else:
            classification.inferred.append("Authentication (JWT default)")

        # Extract AI
        ai_enabled = any(k in lower_brief for k in ["ai", "llm", "gemini", "agent", "sentiment", "nlp", "chatbot"])
        ai_spec = AISpecification(
            enabled=ai_enabled,
            provider="gemini",
            model_family="gemini-1.5-pro",
            capabilities=["text_generation"] if ai_enabled else [],
        )
        if ai_enabled:
            classification.required.append("AI Capability (Gemini)")
        else:
            classification.optional.append("AI Capability (Disabled)")

        # Extract Domain Entities
        entities, relationships = self._extract_domain_entities(trimmed_brief, lower_brief)

        # Build FullStackProjectSpecification
        spec = FullStackProjectSpecification(
            project_name=p_name,
            description=analysis_report.summary,
            domain=DomainSpecification(entities=entities, relationships=relationships),
            clients=clients_spec,
            backend=backend_spec,
            database=db_spec,
            auth=auth_spec,
            ai=ai_spec,
            infrastructure=InfrastructureSpecification(cache_provider="redis"),
            deployment=DeploymentSpecification(target="docker_compose", ports={"api": 8000, "db": 5432}),
            generation_policy=GenerationPolicy(deterministic=True, overwrite=True, strict_mode=True),
        )

        # Validate resulting specification
        spec.validate()

        return ProjectIntentResult(
            spec=spec,
            classification=classification,
            analysis_report=analysis_report,
            is_valid=True,
        )

    def _extract_project_name(self, brief: str) -> str:
        # Match "name is X" or "called X" or "project X"
        match = re.search(r"(?:for|called|named|project)\s+([A-Z][A-Za-z0-9_]+)", brief)
        if match:
            return match.group(1)
        # Fallback to PascalCase clean name from first few words
        words = [w.capitalize() for w in re.findall(r"[A-Za-z0-9]+", brief)[:3] if len(w) > 2]
        name = "".join(words) or "CustomGeneratedApp"
        return name if len(name) >= 3 else "CustomGeneratedApp"

    def _extract_backend_spec(self, lower_brief: str) -> tuple[BackendSpecification, List[str], List[str]]:
        req, inf = [], []
        if any(k in lower_brief for k in ["c#", "csharp", "aspnet", ".net"]):
            req.append("Backend: C# ASP.NET Core")
            return BackendSpecification(language="csharp", framework="aspnet_core", runtime_version="net8.0"), req, inf
        elif any(k in lower_brief for k in ["python", "fastapi"]):
            req.append("Backend: Python FastAPI")
            return BackendSpecification(language="python", framework="fastapi", runtime_version="python3.11"), req, inf
        else:
            inf.append("Backend: Python FastAPI (default inferred)")
            return BackendSpecification(language="python", framework="fastapi", runtime_version="python3.11"), req, inf

    def _extract_clients_spec(self, lower_brief: str) -> tuple[List[ClientSpecification], List[str], List[str]]:
        req, inf = [], []
        clients = []

        if any(k in lower_brief for k in ["flutter", "mobile", "ios", "android"]):
            req.append("Client: Flutter Mobile")
            clients.append(
                ClientSpecification(
                    platform="mobile",
                    framework="flutter",
                    language="dart",
                    api_client_strategy="dio",
                    state_management="provider",
                )
            )

        if any(k in lower_brief for k in ["react", "web", "frontend", "typescript", "dashboard"]) or not clients:
            if "react" in lower_brief or "typescript" in lower_brief:
                req.append("Client: React TypeScript Web")
            else:
                inf.append("Client: React TypeScript Web (default inferred)")
            clients.append(
                ClientSpecification(
                    platform="web",
                    framework="react",
                    language="typescript",
                    api_client_strategy="axios",
                    state_management="zustand",
                )
            )

        return clients, req, inf

    def _extract_database_spec(self, lower_brief: str) -> tuple[DatabaseSpecification, List[str], List[str]]:
        req, inf = [], []
        if any(k in lower_brief for k in ["sqlserver", "sql server", "mssql"]):
            req.append("Database: SQL Server")
            return DatabaseSpecification(engine="sqlserver", migration_strategy="ef_core_migrations"), req, inf
        elif any(k in lower_brief for k in ["postgres", "postgresql"]):
            req.append("Database: PostgreSQL")
            return DatabaseSpecification(engine="postgresql", migration_strategy="alembic"), req, inf
        else:
            inf.append("Database: PostgreSQL (default inferred)")
            return DatabaseSpecification(engine="postgresql", migration_strategy="alembic"), req, inf

    def _extract_domain_entities(
        self, brief: str, lower_brief: str
    ) -> tuple[List[DomainEntity], List[DomainEntityRelationship]]:
        # Candidate entity words capitalized in text or common business nouns
        entity_keywords = [
            "Organization", "Tenant", "Customer", "Ticket", "User", "Order", "Product",
            "Invoice", "Item", "Account", "Task", "Project", "Lead", "AuditRecord"
        ]
        found_entities: List[str] = []
        for kw in entity_keywords:
            if re.search(r"\b" + kw.lower() + r"s?\b", lower_brief):
                found_entities.append(kw)

        if not found_entities:
            found_entities = ["Item", "User"]

        entities: List[DomainEntity] = []
        for name in found_entities:
            fields = [
                DomainEntityField("id", "uuid", is_primary_key=True, is_required=True, description="Primary ID"),
                DomainEntityField("name", "string", is_required=True, description=f"{name} name or title"),
                DomainEntityField("status", "string", is_required=True, description=f"{name} lifecycle status"),
            ]
            entities.append(DomainEntity(entity_name=name, fields=fields, description=f"Entity representing {name}"))

        relationships: List[DomainEntityRelationship] = []
        if len(entities) >= 2:
            relationships.append(
                DomainEntityRelationship(
                    from_entity=entities[1].entity_name,
                    to_entity=entities[0].entity_name,
                    relationship_type="one_to_many",
                    foreign_key=f"{entities[0].entity_name.lower()}_id",
                )
            )

        return entities, relationships
