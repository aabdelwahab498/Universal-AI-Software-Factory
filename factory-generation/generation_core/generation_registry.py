"""
Generation Registry (v0.19.0)
Registry mapping supported languages, frameworks, and generator components.
"""

from typing import Dict, Any, List, Optional


class GenerationRegistry:
    """
    Registry for generation capability specifications.
    """

    SUPPORTED_LANGUAGES = ["csharp", "python", "typescript", "java", "go", "rust", "dart"]
    SUPPORTED_FRAMEWORKS = [
        "aspnet", "react", "fastapi", "nestjs", "spring", "flutter", "nextjs", "angular", "vue", "express"
    ]
    SUPPORTED_DATABASES = ["sqlserver", "postgresql", "mysql", "mongodb", "redis"]

    def is_language_supported(self, lang: str) -> bool:
        """Checks if a programming language target is supported."""
        return lang.lower() in self.SUPPORTED_LANGUAGES

    def is_framework_supported(self, framework: str) -> bool:
        """Checks if a framework target is supported."""
        return framework.lower() in self.SUPPORTED_FRAMEWORKS
