"""
Generation Context (v0.19.0)
Generation context configuration containing project specifications, target stack, and language targets.
"""

from typing import Dict, Any, List, Optional


class GenerationContext:
    """
    Context parameters for autonomous software generation.
    """

    def __init__(
        self,
        project_name: str = "generated_app",
        business_idea: str = "Enterprise SaaS Platform",
        language: str = "python",
        backend_framework: str = "fastapi",
        frontend_framework: str = "react",
        database_type: str = "postgresql"
    ):
        self.project_name: str = project_name
        self.business_idea: str = business_idea
        self.language: str = language.lower()
        self.backend_framework: str = backend_framework.lower()
        self.frontend_framework: str = frontend_framework.lower()
        self.database_type: str = database_type.lower()
        self.metadata: Dict[str, Any] = {}
