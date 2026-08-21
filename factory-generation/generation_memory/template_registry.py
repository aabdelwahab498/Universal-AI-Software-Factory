"""
Template Registry (v0.19.0)
Registry storing pre-approved software project templates.
"""

from typing import Dict, Any, List, Optional


class TemplateRegistry:
    """
    Manages reusable repository starter templates.
    """

    def get_template(self, template_name: str = "saas_platform") -> Dict[str, Any]:
        """Returns template metadata."""
        return {
            "template_name": template_name,
            "architecture": "Clean Architecture",
            "supported_frameworks": ["FastAPI", "React", "PostgreSQL"]
        }
