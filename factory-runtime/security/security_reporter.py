import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .risk_analyzer import ProjectRiskAssessment
from .compliance_engine import ComplianceReport
from .code_security_analyzer import CodeSecurityFinding

@dataclass
class ExecutiveSecurityDashboard:
    project_id: str
    risk_assessment: ProjectRiskAssessment
    compliance_report: ComplianceReport
    findings: List[CodeSecurityFinding] = field(default_factory=list)
    generated_at: float = field(default_factory=time.time)

class SecurityReporter:
    """
    Generates security dashboards, compliance reports, and executive audit summaries.
    """
    def generate_dashboard(
        self,
        project_id: str,
        risk_assessment: ProjectRiskAssessment,
        compliance_report: ComplianceReport,
        findings: List[CodeSecurityFinding]
    ) -> ExecutiveSecurityDashboard:
        return ExecutiveSecurityDashboard(
            project_id=project_id,
            risk_assessment=risk_assessment,
            compliance_report=compliance_report,
            findings=findings
        )
