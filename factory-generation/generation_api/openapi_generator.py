"""
OpenAPI Generator (v0.19.0)
Generates OpenAPI 3.0 / Swagger specification JSON dictionary.
"""

from typing import Dict, Any, List, Optional


class OpenAPIGenerator:
    """
    Generates OpenAPI 3.0 specification document.
    """

    def generate_openapi_spec(self, title: str = "Generated API") -> Dict[str, Any]:
        """Generates OpenAPI specification dict."""
        return {
            "openapi": "3.0.3",
            "info": {"title": title, "version": "1.0.0"},
            "paths": {
                "/health": {
                    "get": {
                        "summary": "Health check",
                        "responses": {"200": {"description": "API is healthy"}}
                    }
                }
            }
        }
