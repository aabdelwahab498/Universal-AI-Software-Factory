"""
Mock Generator (v0.19.0)
Generates mock objects, test doubles, and fixture generators.
"""

from typing import Dict, Any, List, Optional


class MockGenerator:
    """
    Generates test mock objects.
    """

    def generate_mock_repository(self, entity_name: str = "User") -> str:
        """Generates mock repository class code string."""
        return f"""class Mock{entity_name}Repository:
    def __init__(self):
        self.entities = []

    def get_by_id(self, entity_id: int):
        return {{"id": entity_id, "name": "Mock {entity_name}"}}
"""
