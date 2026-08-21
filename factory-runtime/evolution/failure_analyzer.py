from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class RootCauseAnalysis:
    problem: str
    impact: str
    possible_causes: List[str] = field(default_factory=list)
    recommended_fixes: List[str] = field(default_factory=list)

class FailureAnalyzer:
    """
    Analyzes failed execution tasks, security blocks, and rejected reviews to produce Root Cause Analysis (RCA) reports.
    """
    def analyze_failure(self, task_name: str, error_message: str, category: str = "execution") -> RootCauseAnalysis:
        problem = f"Failure in '{task_name}': {error_message}"
        impact = f"Stalled execution pipeline step '{task_name}'."

        causes = [
            f"Unhandled exception or syntax error in task logic.",
            f"Timeout or quota restriction on provider call."
        ]

        fixes = [
            f"Enhance prompt instruction clarity for agent executing '{task_name}'.",
            f"Add retry handler and quality checkpoint before proceeding."
        ]

        if "security" in category.lower():
            causes.append("Policy violation or hardcoded secret detected by Security Engine.")
            fixes.append("Refactor code to inject credentials via SecretsManager.")

        return RootCauseAnalysis(
            problem=problem,
            impact=impact,
            possible_causes=causes,
            recommended_fixes=fixes
        )
