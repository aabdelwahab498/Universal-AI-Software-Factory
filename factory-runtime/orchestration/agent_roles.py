# factory-runtime/orchestration/agent_roles.py
"""Structured Agent Roles - Core Engineering Workforce Specifications & Capabilities."""

from __future__ import annotations
import uuid
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class AgentRoleDefinition:
    role_name: str
    title: str
    description: str
    primary_responsibilities: List[str]
    allowed_tools: List[str]
    input_artifacts: List[str]
    output_artifacts: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "role_name": self.role_name,
            "title": self.title,
            "description": self.description,
            "primary_responsibilities": self.primary_responsibilities,
            "allowed_tools": self.allowed_tools,
            "input_artifacts": self.input_artifacts,
            "output_artifacts": self.output_artifacts
        }


class AgentRoleRegistry:
    """Registry providing standard operational specifications for the 6 core engineering workforce roles."""

    def __init__(self) -> None:
        self.roles: Dict[str, AgentRoleDefinition] = {}
        self._register_default_roles()

    def _register_default_roles(self) -> None:
        defaults = [
            AgentRoleDefinition(
                role_name="product_analyst",
                title="Product Analyst Agent",
                description="Translates high-level requirements into user stories and acceptance criteria.",
                primary_responsibilities=["requirements_understanding", "user_stories", "acceptance_criteria"],
                allowed_tools=["read_file", "search_docs", "write_prd"],
                input_artifacts=["user_prompt", "raw_requirements"],
                output_artifacts=["prd.md", "user_stories.json"]
            ),
            AgentRoleDefinition(
                role_name="solution_architect",
                title="Solution Architect Agent",
                description="Designs system architecture, technology stacks, and technical specifications.",
                primary_responsibilities=["architecture_decisions", "technology_selection", "system_design"],
                allowed_tools=["architecture_planner", "adr_recorder", "diagram_generator"],
                input_artifacts=["prd.md"],
                output_artifacts=["architecture.md", "tech_stack.json", "adrs.json"]
            ),
            AgentRoleDefinition(
                role_name="backend_engineer",
                title="Backend Engineer Agent",
                description="Implements APIs, database schemas, and server-side business logic.",
                primary_responsibilities=["api_implementation", "database_design", "business_logic"],
                allowed_tools=["code_generator", "db_migrator", "test_runner"],
                input_artifacts=["architecture.md", "tech_stack.json"],
                output_artifacts=["api_routes.py", "db_models.py", "services.py"]
            ),
            AgentRoleDefinition(
                role_name="frontend_engineer",
                title="Frontend Engineer Agent",
                description="Develops user interfaces, web components, and client-side architecture.",
                primary_responsibilities=["ui_implementation", "frontend_architecture", "state_management"],
                allowed_tools=["ui_component_builder", "css_styler", "asset_generator"],
                input_artifacts=["prd.md", "api_routes.py"],
                output_artifacts=["components.tsx", "pages.tsx", "styles.css"]
            ),
            AgentRoleDefinition(
                role_name="qa_engineer",
                title="QA Engineer Agent",
                description="Formulates testing strategies, generates test suites, and validates code.",
                primary_responsibilities=["testing_strategy", "validation", "integration_testing"],
                allowed_tools=["pytest_runner", "coverage_analyzer", "bug_reporter"],
                input_artifacts=["api_routes.py", "components.tsx"],
                output_artifacts=["test_suite.py", "qa_report.md"]
            ),
            AgentRoleDefinition(
                role_name="security_reviewer",
                title="Security Reviewer Agent",
                description="Audits codebase for security vulnerabilities, secrets, and OWASP compliance.",
                primary_responsibilities=["security_analysis", "vulnerability_detection", "compliance"],
                allowed_tools=["secret_scanner", "static_analyzer", "owasp_checker"],
                input_artifacts=["api_routes.py", "db_models.py"],
                output_artifacts=["security_audit.md", "compliance_report.json"]
            )
        ]

        for r in defaults:
            self.roles[r.role_name] = r

    def get_role(self, role_name: str) -> Optional[AgentRoleDefinition]:
        return self.roles.get(role_name.lower())

    def list_roles(self) -> List[AgentRoleDefinition]:
        return list(self.roles.values())
