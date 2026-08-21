"""
Controller Generator (v0.19.0)
Generates API Controllers and HTTP route handlers.
"""

from typing import Dict, Any, List, Optional


class ControllerGenerator:
    """
    Generates API controller classes and routes.
    """

    def generate_controller(self, entity_name: str = "User") -> str:
        """Generates controller code string."""
        return f"""from fastapi import APIRouter

router = APIRouter(prefix="/{entity_name.lower()}s", tags=["{entity_name}s"])

@router.get("/")
def get_{entity_name.lower()}s():
    return [{{"id": 1, "name": "Sample {entity_name}"}}]
"""
