"""
Autonomous AI Software Architect Engine Models (v1.0.0)
Defines domain and architecture dataclasses: RequirementAnalysisReport, DomainArchitectureModel,
ArchitectureDecision, TechStackDecision, DatabaseArchitectureReport, APIArchitectureReport,
EventArchitectureReport, SecurityReport, ObservabilityReport, DeploymentReport, ADRRecord,
RoadmapReport, ArchitectureValidationResult, and MasterArchitectureReport.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class RequirementSpec:
    """Input prompt and initial requirements specification."""
    system_name: str
    domain_type: str  # CRUD, MARKETPLACE, ERP, HOSPITAL, EDUCATION, AI_SAAS, MICROSERVICES, MIGRATION, ENTERPRISE
    description: str
    target_scale: str = "MEDIUM"  # SMALL, MEDIUM, LARGE, ENTERPRISE
    expected_users: int = 10000
    security_level: str = "HIGH"
    compliance_needs: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "system_name": self.system_name,
            "domain_type": self.domain_type,
            "description": self.description,
            "target_scale": self.target_scale,
            "expected_users": self.expected_users,
            "security_level": self.security_level,
            "compliance_needs": self.compliance_needs
        }


@dataclass
class RequirementAnalysisReport:
    """Detailed requirements analysis report."""
    functional_requirements: List[str] = field(default_factory=list)
    non_functional_requirements: List[str] = field(default_factory=list)
    business_goals: List[str] = field(default_factory=list)
    business_rules: List[str] = field(default_factory=list)
    actors: List[str] = field(default_factory=list)
    roles: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)
    user_stories: List[Dict[str, str]] = field(default_factory=list)
    use_cases: List[Dict[str, str]] = field(default_factory=list)
    acceptance_criteria: List[str] = field(default_factory=list)
    external_systems: List[str] = field(default_factory=list)
    integrations: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    compliance: List[str] = field(default_factory=list)
    ai_requirements: List[str] = field(default_factory=list)
    performance_requirements: List[str] = field(default_factory=list)
    availability_requirements: List[str] = field(default_factory=list)
    reliability_requirements: List[str] = field(default_factory=list)
    scalability_requirements: List[str] = field(default_factory=list)
    security_requirements: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "functional_requirements": self.functional_requirements,
            "non_functional_requirements": self.non_functional_requirements,
            "business_goals": self.business_goals,
            "actors": self.actors,
            "roles": self.roles,
            "permissions": self.permissions,
            "external_systems": self.external_systems,
            "compliance": self.compliance,
            "ai_requirements": self.ai_requirements
        }


@dataclass
class DomainArchitectureModel:
    """Domain-Driven Design (DDD) domain architecture model."""
    domains: List[str] = field(default_factory=list)
    subdomains: List[str] = field(default_factory=list)
    bounded_contexts: List[str] = field(default_factory=list)
    aggregates: List[str] = field(default_factory=list)
    entities: List[Dict[str, Any]] = field(default_factory=list)
    value_objects: List[str] = field(default_factory=list)
    repositories: List[str] = field(default_factory=list)
    factories: List[str] = field(default_factory=list)
    policies: List[str] = field(default_factory=list)
    specifications: List[str] = field(default_factory=list)
    domain_services: List[str] = field(default_factory=list)
    domain_events: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "domains": self.domains,
            "bounded_contexts": self.bounded_contexts,
            "aggregates": self.aggregates,
            "entities_count": len(self.entities),
            "domain_events": self.domain_events
        }


@dataclass
class ArchitectureDecision:
    """Architecture style decision rationale."""
    architecture_style: str  # Clean Architecture, Vertical Slice, DDD, CQRS, Microservices, Event Driven
    reasoning: str
    advantages: List[str] = field(default_factory=list)
    tradeoffs: List[str] = field(default_factory=list)
    risks: List[str] = field(default_factory=list)
    alternatives: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "architecture_style": self.architecture_style,
            "reasoning": self.reasoning,
            "advantages": self.advantages,
            "tradeoffs": self.tradeoffs,
            "risks": self.risks,
            "alternatives": self.alternatives
        }


@dataclass
class TechStackDecision:
    """Technology selection decision per stack component."""
    category: str  # FRONTEND, BACKEND, DATABASE, MESSAGING, STORAGE, AUTH, CACHE, SEARCH
    selected_technology: str
    reasoning: str
    alternatives: List[str] = field(default_factory=list)
    compatibility_score: float = 100.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": self.category,
            "selected_technology": self.selected_technology,
            "reasoning": self.reasoning,
            "alternatives": self.alternatives,
            "compatibility_score": self.compatibility_score
        }


@dataclass
class DatabaseArchitectureReport:
    """Database design specification."""
    database_type: str
    tables: List[Dict[str, Any]] = field(default_factory=list)
    relationships: List[Dict[str, str]] = field(default_factory=list)
    indexes: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    foreign_keys: List[str] = field(default_factory=list)
    partitioning_strategy: str = "Horizontal by Tenant / Date"
    normalization_level: str = "3NF"
    migration_strategy: str = "Automated Versioned Migrations"
    er_diagram_mermaid: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "database_type": self.database_type,
            "tables_count": len(self.tables),
            "indexes_count": len(self.indexes),
            "normalization_level": self.normalization_level
        }


@dataclass
class APIArchitectureReport:
    """API contract specification."""
    protocol: str = "REST"
    openapi_spec: Dict[str, Any] = field(default_factory=dict)
    dtos: List[str] = field(default_factory=list)
    commands: List[str] = field(default_factory=list)
    queries: List[str] = field(default_factory=list)
    endpoints: List[Dict[str, Any]] = field(default_factory=list)
    authentication: str = "Bearer JWT"
    authorization: str = "RBAC Policy"
    pagination_strategy: str = "Cursor / PageNumber"
    error_models: List[str] = field(default_factory=list)
    versioning_strategy: str = "URI Versioning (/api/v1)"
    webhooks: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "protocol": self.protocol,
            "endpoints_count": len(self.endpoints),
            "authentication": self.authentication,
            "versioning": self.versioning_strategy
        }


@dataclass
class EventArchitectureReport:
    """Event-Driven architecture specification."""
    domain_events: List[str] = field(default_factory=list)
    integration_events: List[str] = field(default_factory=list)
    queues: List[str] = field(default_factory=list)
    topics: List[str] = field(default_factory=list)
    publishers: List[str] = field(default_factory=list)
    consumers: List[str] = field(default_factory=list)
    retry_policies: List[str] = field(default_factory=list)
    dead_letter_queues: List[str] = field(default_factory=list)
    saga_flows: List[str] = field(default_factory=list)
    event_flow_diagram_mermaid: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "domain_events_count": len(self.domain_events),
            "topics_count": len(self.topics),
            "queues_count": len(self.queues)
        }


@dataclass
class SecurityReport:
    """Security architecture specification."""
    rbac_matrix: Dict[str, List[str]] = field(default_factory=dict)
    jwt_strategy: str = "HS256 / RS256 Asymmetric Key Pair"
    oauth_strategy: str = "OAuth2 / OpenID Connect PKCE"
    secrets_management: str = "Vault / HashiCorp / Environment Secrets"
    encryption_at_rest: str = "AES-256 GCM"
    encryption_in_transit: str = "TLS 1.3"
    audit_logging: str = "Structured Audit Event Trail"
    owasp_protections: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "jwt_strategy": self.jwt_strategy,
            "roles": list(self.rbac_matrix.keys()),
            "owasp_protections_count": len(self.owasp_protections)
        }


@dataclass
class ObservabilityReport:
    """Observability & Telemetry specification."""
    logging_strategy: str = "Structured JSON (Serilog / Structlog)"
    tracing_config: str = "OpenTelemetry Distributed Tracing"
    metrics_config: str = "Prometheus Metrics Exporter"
    dashboards: List[str] = field(default_factory=list)
    health_checks: List[str] = field(default_factory=list)
    alerting_rules: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "logging_strategy": self.logging_strategy,
            "tracing": self.tracing_config,
            "metrics": self.metrics_config
        }


@dataclass
class DeploymentReport:
    """Deployment & Container Orchestration specification."""
    containerization: str = "Multi-Stage Docker"
    orchestration: str = "Kubernetes / Docker Compose"
    ingress: str = "Nginx / Traefik / Ambassador"
    cicd_pipeline: str = "GitHub Actions Workflow"
    deployment_strategy: str = "Blue-Green / Canary"
    manifests: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "containerization": self.containerization,
            "orchestration": self.orchestration,
            "deployment_strategy": self.deployment_strategy
        }


@dataclass
class ADRRecord:
    """Architecture Decision Record (ADR)."""
    adr_id: str
    title: str
    status: str = "ACCEPTED"  # PROPOSED, ACCEPTED, REJECTED, SUPERSEDED
    decision: str = ""
    context: str = ""
    alternatives: List[str] = field(default_factory=list)
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)
    tradeoffs: List[str] = field(default_factory=list)
    consequences: str = ""
    recommendation: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "adr_id": self.adr_id,
            "title": self.title,
            "status": self.status,
            "decision": self.decision,
            "recommendation": self.recommendation
        }


@dataclass
class RoadmapReport:
    """Implementation Roadmap & WBS."""
    epics: List[Dict[str, Any]] = field(default_factory=list)
    features: List[str] = field(default_factory=list)
    modules: List[str] = field(default_factory=list)
    dependencies: List[Dict[str, str]] = field(default_factory=list)
    execution_order: List[str] = field(default_factory=list)
    milestones: List[str] = field(default_factory=list)
    critical_path: List[str] = field(default_factory=list)
    risk_matrix: List[Dict[str, str]] = field(default_factory=list)
    estimated_timeline: str = "4 Sprints (8 Weeks)"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "epics_count": len(self.epics),
            "milestones": self.milestones,
            "timeline": self.estimated_timeline
        }


@dataclass
class ArchitectureValidationResult:
    """Validation result emitted by QualityValidator."""
    is_valid: bool
    architecture_consistency: bool = True
    ddd_consistency: bool = True
    tech_compatibility: bool = True
    dependency_graph_valid: bool = True
    security_valid: bool = True
    scalability_valid: bool = True
    maintainability_score: float = 100.0
    violations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "maintainability_score": self.maintainability_score,
            "violations_count": len(self.violations),
            "violations": self.violations
        }


@dataclass
class MasterArchitectureReport:
    """Master Architecture Blueprint emitted by the Autonomous AI Software Architect Engine."""
    system_name: str
    requirement_analysis: RequirementAnalysisReport
    domain_model: DomainArchitectureModel
    architecture_decision: ArchitectureDecision
    tech_stack: List[TechStackDecision]
    database_architecture: DatabaseArchitectureReport
    api_architecture: APIArchitectureReport
    event_architecture: EventArchitectureReport
    security_architecture: SecurityReport
    observability_architecture: ObservabilityReport
    deployment_architecture: DeploymentReport
    adrs: List[ADRRecord]
    roadmap: RoadmapReport
    validation_result: ArchitectureValidationResult
    quality_score: float = 100.0
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_id": self.report_id,
            "system_name": self.system_name,
            "quality_score": self.quality_score,
            "architecture_style": self.architecture_decision.architecture_style,
            "tech_stack_count": len(self.tech_stack),
            "adrs_count": len(self.adrs),
            "validation": self.validation_result.to_dict(),
            "generated_at": self.generated_at
        }
