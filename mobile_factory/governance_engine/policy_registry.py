"""
Policy Registry (v1.0.0)
Stores enterprise policies, registers governance rules, manages policy versions, enables lookup,
and supports organization-specific policies (Clean Architecture, SOLID, OWASP, GDPR, HIPAA, SOC2, ISO27001).
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.governance_engine.models import GovernancePolicy, ComplianceRequirement, SecurityPolicy


class PolicyRegistry:
    """
    Enterprise Policy Registry managing architectural, security, regulatory, and coding policies.
    """

    def __init__(self) -> None:
        self._policies: Dict[str, GovernancePolicy] = {}
        self._compliance_requirements: Dict[str, ComplianceRequirement] = {}
        self._security_policies: Dict[str, SecurityPolicy] = {}
        self._initialize_default_policies()

    def _initialize_default_policies(self) -> None:
        """Populates registry with default enterprise governance policies."""
        # 1. Architecture Policies
        self.register_policy(GovernancePolicy(
            policy_id="POL-ARCH-001",
            name="Clean Architecture Layer Isolation",
            description="Domain layer must not depend on Application, Infrastructure, or Presentation layers.",
            category="ARCHITECTURE",
            severity="CRITICAL"
        ))
        self.register_policy(GovernancePolicy(
            policy_id="POL-ARCH-002",
            name="SOLID Principles Compliance",
            description="Code must follow Single Responsibility, Open/Closed, Liskov, Interface Segregation, and Dependency Inversion.",
            category="ARCHITECTURE",
            severity="HIGH"
        ))

        # 2. Security Policies (OWASP)
        self.register_policy(GovernancePolicy(
            policy_id="POL-SEC-001",
            name="OWASP No Hardcoded Credentials",
            description="Source code must not contain plain-text passwords, API keys, or private secrets.",
            category="SECURITY",
            severity="CRITICAL"
        ))
        self.register_policy(GovernancePolicy(
            policy_id="POL-SEC-002",
            name="OWASP Mandatory Authorization",
            description="All write and sensitive API endpoints must enforce role-based access control (RBAC).",
            category="SECURITY",
            severity="CRITICAL"
        ))

        # 3. Regulatory Compliance Requirements
        self.register_compliance_requirement(ComplianceRequirement(
            requirement_id="COMP-GDPR",
            standard_name="GDPR",
            description="General Data Protection Regulation requirements for user data privacy.",
            mandatory_controls=["Consent Management", "Data Anonymization", "Right to be Forgotten", "Encryption at Rest"]
        ))
        self.register_compliance_requirement(ComplianceRequirement(
            requirement_id="COMP-HIPAA",
            standard_name="HIPAA",
            description="Health Insurance Portability and Accountability Act controls for ePHI medical data.",
            mandatory_controls=["ePHI Encryption", "Immutable Audit Logging", "Access Control Policy", "TLS 1.3 Transport"]
        ))
        self.register_compliance_requirement(ComplianceRequirement(
            requirement_id="COMP-SOC2",
            standard_name="SOC2",
            description="Service Organization Control 2 security, availability, and confidentiality controls.",
            mandatory_controls=["Access Control", "Change Management Audit", "Continuous Monitoring", "Incident Response"]
        ))
        self.register_compliance_requirement(ComplianceRequirement(
            requirement_id="COMP-ISO27001",
            standard_name="ISO27001",
            description="Information security management system controls.",
            mandatory_controls=["Risk Assessment", "Access Governance", "Cryptographic Controls", "Supplier Security"]
        ))

    def register_policy(self, policy: GovernancePolicy) -> None:
        """Registers a governance policy."""
        self._policies[policy.policy_id] = policy

    def register_compliance_requirement(self, requirement: ComplianceRequirement) -> None:
        """Registers a compliance requirement framework."""
        self._compliance_requirements[requirement.standard_name] = requirement

    def get_policy(self, policy_id: str) -> Optional[GovernancePolicy]:
        """Retrieves policy by ID."""
        return self._policies.get(policy_id)

    def get_compliance_requirement(self, standard_name: str) -> Optional[ComplianceRequirement]:
        """Retrieves compliance requirement by standard name (e.g. GDPR, HIPAA)."""
        return self._compliance_requirements.get(standard_name.upper())

    def list_policies_by_category(self, category: str) -> List[GovernancePolicy]:
        """Returns policies matching a specific category."""
        cat_upper = category.upper()
        return [p for p in self._policies.values() if p.category == cat_upper]
