from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class FunctionalRequirement:
    id: str
    title: str
    description: str
    priority: str = "HIGH"  # HIGH, MEDIUM, LOW

@dataclass
class UserStory:
    id: str
    role: str
    action: str
    benefit: str
    acceptance_criteria: List[str] = field(default_factory=list)

@dataclass
class RequirementAnalysisReport:
    project_name: str
    summary: str
    functional_requirements: List[FunctionalRequirement] = field(default_factory=list)
    non_functional_requirements: List[str] = field(default_factory=list)
    user_stories: List[UserStory] = field(default_factory=list)
    identified_risks: List[str] = field(default_factory=list)
    complexity_estimation: str = "MEDIUM"  # LOW, MEDIUM, HIGH, ENTERPRISE

class RequirementAnalyzer:
    """
    AI-independent requirement processing engine.
    Analyzes raw business prompts/documents and produces structured requirements and user stories.
    """
    def analyze_requirements(self, raw_input: str, project_name: str = "Autonomous Software Project") -> RequirementAnalysisReport:
        lower_input = raw_input.lower()

        # Extract requirements based on domain keywords
        f_reqs = [
            FunctionalRequirement(
                id="FR-001",
                title="User Authentication & Authorization",
                description="Secure login, registration, password hashing, and role-based access controls."
            ),
            FunctionalRequirement(
                id="FR-002",
                title="Core Business Workflow API",
                description=f"RESTful backend services implementing core capabilities for '{project_name}'."
            )
        ]

        if "mobile" in lower_input or "flutter" in lower_input:
            f_reqs.append(FunctionalRequirement(
                id="FR-003",
                title="Mobile Application Interface",
                description="Cross-platform responsive user interface for iOS and Android."
            ))
        else:
            f_reqs.append(FunctionalRequirement(
                id="FR-003",
                title="Web Single Page Application Interface",
                description="Responsive web dashboard for administrative and consumer workflows."
            ))

        nf_reqs = [
            "Performance: API latency under 200ms for 95th percentile.",
            "Security: OWASP Top 10 compliance, SSL/TLS encryption, JWT authentication.",
            "Scalability: Support horizontal auto-scaling up to 10,000 concurrent users.",
            "Availability: 99.9% uptime SLA."
        ]

        stories = [
            UserStory(
                id="US-001",
                role="End User",
                action="log into the application securely",
                benefit="access my personal dashboard and services",
                acceptance_criteria=["Valid credentials return JWT token", "Invalid attempts display error message"]
            ),
            UserStory(
                id="US-002",
                role="Administrator",
                action="manage system settings and users",
                benefit="maintain operational integrity and security",
                acceptance_criteria=["RBAC enforces admin role", "Audit logs record administrative changes"]
            )
        ]

        risks = [
            "Third-party API rate limits and integration latency.",
            "Data privacy compliance (GDPR / HIPAA) requirements."
        ]

        complexity = "MEDIUM"
        if len(raw_input) > 500 or "microservices" in lower_input or "enterprise" in lower_input:
            complexity = "ENTERPRISE"
        elif "simple" in lower_input or "mvp" in lower_input:
            complexity = "LOW"

        return RequirementAnalysisReport(
            project_name=project_name,
            summary=f"Automated requirement analysis generated for '{project_name}'.",
            functional_requirements=f_reqs,
            non_functional_requirements=nf_reqs,
            user_stories=stories,
            identified_risks=risks,
            complexity_estimation=complexity
        )
