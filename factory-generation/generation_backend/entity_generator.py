"""
Entity Generator (v0.19.0)
Generates ORM entity models and domain entities.
"""

from typing import Dict, Any, List, Optional


class EntityGenerator:
    """
    Generates domain entity classes.
    """

    def generate_entity(self, entity_name: str = "User") -> str:
        """Generates domain entity class code string."""
        return f"""from dataclasses import dataclass
from typing import Optional

@dataclass
class {entity_name}:
    id: Optional[int]
    name: str
    email: str
"""
