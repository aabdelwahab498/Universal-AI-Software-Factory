"""
REST Generator (v0.19.0)
Generates RESTful API endpoints and route specifications.
"""

from typing import Dict, Any, List, Optional


class RESTGenerator:
    """
    Generates REST API route specifications.
    """

    def generate_rest_routes(self, resource_name: str = "User") -> Dict[str, Any]:
        """Generates REST endpoint specifications dictionary."""
        return {
            "resource": resource_name,
            "endpoints": [
                {"method": "GET", "path": f"/api/v1/{resource_name.lower()}s"},
                {"method": "POST", "path": f"/api/v1/{resource_name.lower()}s"},
                {"method": "GET", "path": f"/api/v1/{resource_name.lower()}s/{{id}}"},
                {"method": "DELETE", "path": f"/api/v1/{resource_name.lower()}s/{{id}}"}
            ]
        }
