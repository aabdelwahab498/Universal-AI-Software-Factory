"""
Template Engine (v0.19.0)
Code generation string template renderer engine.
"""

from typing import Dict, Any, List, Optional


class TemplateEngine:
    """
    Renders code templates with parameter substitutions.
    """

    def render_template(self, template_str: str, variables: Dict[str, Any]) -> str:
        """Renders code template string."""
        result = template_str
        for key, val in variables.items():
            result = result.replace(f"{{{{{key}}}}}", str(val))
        return result
