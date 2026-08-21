from dataclasses import dataclass
from typing import Dict, Any, List, Optional

@dataclass
class ProjectRiskAssessment:
    project_id: str
    risk_score: float  # 0 to 100
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    factors: Dict[str, float]

class RiskAnalyzer:
    """
    Calculates overall project security and operational risk score.
    """
    def calculate_project_risk(
        self,
        project_id: str,
        security_findings_count: int = 0,
        dependency_vulns_count: int = 0,
        complexity_estimation: str = "MEDIUM"
    ) -> ProjectRiskAssessment:
        sec_factor = min(security_findings_count * 15.0, 50.0)
        dep_factor = min(dependency_vulns_count * 10.0, 30.0)
        comp_factor = 20.0 if complexity_estimation == "ENTERPRISE" else 10.0

        total_score = min(sec_factor + dep_factor + comp_factor, 100.0)

        level = "LOW"
        if total_score >= 75.0:
            level = "CRITICAL"
        elif total_score >= 50.0:
            level = "HIGH"
        elif total_score >= 25.0:
            level = "MEDIUM"

        return ProjectRiskAssessment(
            project_id=project_id,
            risk_score=round(total_score, 2),
            risk_level=level,
            factors={
                "security_findings": sec_factor,
                "dependency_vulnerabilities": dep_factor,
                "complexity": comp_factor
            }
        )
