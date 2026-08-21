"""
Governance Engine Models (v1.0.0)
Defines GovernancePolicy, ComplianceRequirement, ComplianceControl, AuditRecord,
SecurityPolicy, EngineeringStandard, ArchitectureRule, QualityRule, GovernanceViolation,
RiskAssessment, ComplianceReport, and GovernanceReport dataclasses.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class GovernancePolicy:
    """Enterprise policy definition."""
    policy_id: str
    name: str
    description: str
    category: str  # ARCHITECTURE, SECURITY, COMPLIANCE, QUALITY, CODING
    severity: str = "HIGH"  # LOW, MEDIUM, HIGH, CRITICAL
    rule_logic: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "policy_id": self.policy_id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "severity": self.severity
        }


@dataclass
class ComplianceRequirement:
    """Regulatory or industry compliance requirement (GDPR, HIPAA, SOC2, ISO27001)."""
    requirement_id: str
    standard_name: str
    description: str
    mandatory_controls: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "requirement_id": self.requirement_id,
            "standard_name": self.standard_name,
            "description": self.description,
            "mandatory_controls": self.mandatory_controls
        }


@dataclass
class ComplianceControl:
    """Specific security or privacy control status."""
    control_id: str
    title: str
    description: str
    status: str = "PASS"  # PASS, WARNING, FAILED

    def to_dict(self) -> Dict[str, Any]:
        return {
            "control_id": self.control_id,
            "title": self.title,
            "description": self.description,
            "status": self.status
        }


@dataclass
class AuditRecord:
    """Immutable audit trail record documenting decisions and agent approvals."""
    record_id: str
    timestamp: str
    actor: str
    action: str
    reasoning: str
    evidence: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "timestamp": self.timestamp,
            "actor": self.actor,
            "action": self.action,
            "reasoning": self.reasoning,
            "evidence": self.evidence
        }


@dataclass
class SecurityPolicy:
    """Security policy rule definition."""
    policy_id: str
    name: str
    level: str  # MANDATORY, RECOMMENDED
    owasp_category: str
    rule_statement: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "policy_id": self.policy_id,
            "name": self.name,
            "level": self.level,
            "owasp_category": self.owasp_category,
            "rule_statement": self.rule_statement
        }


@dataclass
class EngineeringStandard:
    """Technology-specific coding or architectural standard."""
    standard_id: str
    stack_category: str  # BACKEND, FRONTEND, MOBILE, AI
    rule_description: str
    enforcement_level: str = "STRICT"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "standard_id": self.standard_id,
            "stack_category": self.stack_category,
            "rule_description": self.rule_description,
            "enforcement_level": self.enforcement_level
        }


@dataclass
class ArchitectureRule:
    """Architecture layer dependency rule."""
    rule_id: str
    layer_source: str
    layer_target: str
    allowed: bool
    description: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "layer_source": self.layer_source,
            "layer_target": self.layer_target,
            "allowed": self.allowed,
            "description": self.description
        }


@dataclass
class QualityRule:
    """Code quality metric rule."""
    rule_id: str
    metric: str
    min_threshold: float
    max_threshold: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "metric": self.metric,
            "min_threshold": self.min_threshold,
            "max_threshold": self.max_threshold
        }


@dataclass
class GovernanceViolation:
    """Violation detected by compliance or governance engines."""
    violation_id: str
    policy_name: str
    category: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    message: str
    file_path: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "violation_id": self.violation_id,
            "policy_name": self.policy_name,
            "category": self.category,
            "severity": self.severity,
            "message": self.message,
            "file_path": self.file_path
        }


@dataclass
class RiskAssessment:
    """Risk assessment matrix evaluating technical, security, and business risks."""
    overall_risk_level: str = "LOW"  # LOW, MEDIUM, HIGH, CRITICAL
    technical_risks: List[str] = field(default_factory=list)
    security_risks: List[str] = field(default_factory=list)
    business_risks: List[str] = field(default_factory=list)
    mitigation_plan: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall_risk_level": self.overall_risk_level,
            "technical_risks_count": len(self.technical_risks),
            "security_risks_count": len(self.security_risks),
            "business_risks_count": len(self.business_risks),
            "mitigation_plan": self.mitigation_plan
        }


@dataclass
class ComplianceReport:
    """Sub-report for a specific compliance framework."""
    standard_name: str
    status: str = "PASS"  # PASS, WARNING, FAILED
    controls: List[ComplianceControl] = field(default_factory=list)
    violations: List[GovernanceViolation] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "standard_name": self.standard_name,
            "status": self.status,
            "controls_count": len(self.controls),
            "violations_count": len(self.violations)
        }


@dataclass
class GovernanceReport:
    """Master Enterprise Governance & Compliance Report."""
    project_name: str
    compliance_score: float = 100.0
    security_score: float = 100.0
    architecture_score: float = 100.0
    overall_status: str = "PASS"  # PASS, WARNING, BLOCKED
    violations: List[GovernanceViolation] = field(default_factory=list)
    audit_records: List[AuditRecord] = field(default_factory=list)
    risk_assessment: RiskAssessment = field(default_factory=RiskAssessment)
    recommendations: List[str] = field(default_factory=list)
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_name,
            "compliance_score": self.compliance_score,
            "security_score": self.security_score,
            "architecture_score": self.architecture_score,
            "overall_status": self.overall_status,
            "violations_count": len(self.violations),
            "audit_records_count": len(self.audit_records),
            "overall_risk_level": self.risk_assessment.overall_risk_level,
            "generated_at": self.generated_at
        }
