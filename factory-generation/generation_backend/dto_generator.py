"""
DTO Generator (v0.19.0)
Generates Data Transfer Objects (DTOs) and request/response validation schemas.
"""

from typing import Dict, Any, List, Optional


class DTOGenerator:
    """
    Generates DTO schemas.
    """

    def generate_dto(self, entity_name: str = "User") -> str:
        """Generates DTO code string."""
        return f"""from pydantic import BaseModel, EmailStr

class Create{entity_name}DTO(BaseModel):
    name: str
    email: EmailStr

class {entity_name}ResponseDTO(BaseModel):
    id: int
    name: str
    email: EmailStr
"""
