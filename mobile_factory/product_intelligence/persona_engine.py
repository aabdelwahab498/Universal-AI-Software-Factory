"""
Persona Generation Engine (v1.0.0)
Generates user personas across Primary, Secondary, Admin, and Enterprise roles.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.product_intelligence.models import UserPersona


class PersonaGenerationEngine:
    """
    Autonomous user persona generation engine.
    """

    def generate_personas(self, idea_prompt: str, actors: List[str]) -> List[UserPersona]:
        """
        Generates realistic user persona profiles based on domain actors and prompt.

        Returns:
            List of UserPersona objects.
        """
        idea_lower = idea_prompt.lower()
        personas: List[UserPersona] = []

        if "quran" in idea_lower or "education" in idea_lower:
            personas.append(UserPersona(
                name="Tariq (Student)",
                role="Child / Learner",
                goals=["Learn Surahs easily", "Earn badges for correct recitation"],
                frustrations=["Boring traditional memorization", "Lack of instant feedback"],
                behaviors=["Prefers gamified mobile apps", "Visual and audio learner"],
                technical_level="LOW"
            ))
            personas.append(UserPersona(
                name="Fatima (Parent)",
                role="Parent / Guardian",
                goals=["Track child's daily Quran progress", "Ensure authentic Tajweed education"],
                frustrations=["No visibility into teacher sessions", "Busy work schedule"],
                behaviors=["Checks mobile progress notifications daily"],
                technical_level="MEDIUM"
            ))
            personas.append(UserPersona(
                name="Sheikh Ahmed (Teacher)",
                role="Teacher / Instructor",
                goals=["Manage student classes efficiently", "Assign weekly memorization goals"],
                frustrations=["Manual paper tracking", "Difficulty assessing offline practice"],
                behaviors=["Uses web dashboard to manage student rosters"],
                technical_level="MEDIUM"
            ))
            personas.append(UserPersona(
                name="Admin User",
                role="Admin",
                goals=["Manage system users, curriculum content, and AI tutors"],
                frustrations=["System downtime", "Unauthorized access"],
                behaviors=["Configures system roles and views system analytics"],
                technical_level="HIGH"
            ))
        elif "marketplace" in idea_lower:
            personas.append(UserPersona(
                name="Alice (Buyer)",
                role="Buyer / Customer",
                goals=["Find quality products quickly", "Secure online payment"],
                frustrations=["Slow checkout", "Hidden shipping fees"],
                behaviors=["Mobile shopper using credit card / digital wallet"],
                technical_level="MEDIUM"
            ))
            personas.append(UserPersona(
                name="Bob (Seller)",
                role="Seller / Merchant",
                goals=["List inventory seamlessly", "Manage incoming orders and payouts"],
                frustrations=["High transaction fees", "Complex inventory tracking"],
                behaviors=["Uses web seller portal daily"],
                technical_level="MEDIUM"
            ))
            personas.append(UserPersona(
                name="Admin User",
                role="Admin",
                goals=["Oversee transactions, resolve disputes, enforce compliance"],
                frustrations=["Fraudulent seller accounts"],
                behaviors=["Uses admin console"],
                technical_level="HIGH"
            ))
        else:
            personas.append(UserPersona(
                name="Alex (Primary User)",
                role="Primary User",
                goals=["Organize tasks and boost daily productivity"],
                frustrations=["Cluttered interfaces", "Missing offline sync"],
                behaviors=["Daily active user on mobile and desktop"],
                technical_level="MEDIUM"
            ))
            personas.append(UserPersona(
                name="Sarah (Team Collaborator)",
                role="Secondary User",
                goals=["Share workspace items and collaborate"],
                frustrations=["Notification spam"],
                behaviors=["Uses web interface for team projects"],
                technical_level="MEDIUM"
            ))
            personas.append(UserPersona(
                name="Admin User",
                role="Admin",
                goals=["Manage tenant settings and security policies"],
                frustrations=["Configuration complexity"],
                behaviors=["Uses admin dashboard"],
                technical_level="HIGH"
            ))

        return personas
