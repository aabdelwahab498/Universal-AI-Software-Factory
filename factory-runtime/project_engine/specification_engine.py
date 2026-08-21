from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .requirement_analyzer import RequirementAnalysisReport

@dataclass
class SoftwareSpecificationSet:
    prd: str
    srs: str
    technical_spec: str
    api_spec: str
    database_spec: str
    ui_spec: str

class SpecificationEngine:
    """
    Generates formal software specifications (PRD, SRS, Tech Spec, API Spec, DB Spec, UI Spec).
    """
    def generate_specifications(self, report: RequirementAnalysisReport) -> SoftwareSpecificationSet:
        p_name = report.project_name

        prd = f"# Product Requirement Document (PRD): {p_name}\n\n## Overview\n{report.summary}\n\n## Complexity\n{report.complexity_estimation}\n"
        srs = f"# Software Requirement Specification (SRS): {p_name}\n\n## Functional Requirements\n"
        for fr in report.functional_requirements:
            srs += f"- **[{fr.id}] {fr.title}**: {fr.description}\n"

        srs += "\n## Non-Functional Requirements\n"
        for nfr in report.non_functional_requirements:
            srs += f"- {nfr}\n"

        tech_spec = f"# Technical Specification: {p_name}\n\n## Architecture Blueprint\nModular layered architecture with RESTful services and relational database storage.\n"

        api_spec = f"# API Specification: {p_name}\n\n## Endpoints\n- `POST /api/v1/auth/login`: Authenticate user\n- `GET /api/v1/resource`: Fetch resources\n"

        db_spec = f"# Database Specification: {p_name}\n\n## Relational Schema\n- `users` (id UUID PRIMARY KEY, email VARCHAR, password_hash VARCHAR, created_at TIMESTAMP)\n"

        ui_spec = f"# UI Specification: {p_name}\n\n## Components\n- Navigation Bar\n- User Dashboard\n- Settings Panel\n"

        return SoftwareSpecificationSet(
            prd=prd,
            srs=srs,
            technical_spec=tech_spec,
            api_spec=api_spec,
            database_spec=db_spec,
            ui_spec=ui_spec
        )
