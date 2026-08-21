"""
Template Engine (v1.0.0)
Loads template strings, executes variable substitution, and formats output source files.
"""

from __future__ import annotations
from typing import Dict, Any


class TemplateEngine:
    """Engine executing variable replacement and source code template rendering."""

    def render_template(self, template_content: str, variables: Dict[str, Any]) -> str:
        """
        Renders template_content by substituting {{variable_name}} placeholders with values.

        Returns:
            Rendered source string.
        """
        rendered = template_content
        for key, val in variables.items():
            placeholder = f"{{{{{key}}}}}"
            rendered = rendered.replace(placeholder, str(val))
        return rendered
