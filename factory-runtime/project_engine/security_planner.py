from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class SecurityPlan:
    auth_mechanism: str
    rbac_roles: List[str] = field(default_factory=list)
    encryption_standards: Dict[str, str] = field(default_factory=dict)
    compliance_checklists: List[str] = field(default_factory=list)

class SecurityPlanner:
    """
    Generates security architecture, authentication policies, RBAC roles, and compliance checklists.
    """
    def plan_security(self) -> SecurityPlan:
        return SecurityPlan(
            auth_mechanism="OAuth2 + JWT Bearer Tokens with RSA-256 Signatures",
            rbac_roles=["Admin", "ProjectManager", "Developer", "Viewer"],
            encryption_standards={
                "at_rest": "AES-256 GCM",
                "in_transit": "TLS 1.3"
            },
            compliance_checklists=[
                "OWASP Top 10 Security Audit",
                "Input Validation & Sanitization",
                "CORS & CSRF Protection",
                "Rate Limiting & Throttling",
                "Secret Rotation Protocol"
            ]
        )
