"""
User Story Generator (v1.0.0)
Generates user stories with acceptance criteria structured in Epic -> Feature -> User Story hierarchy.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.product_intelligence.models import (
    FeatureSpecification, UserPersona, UserStory
)


class UserStoryGenerator:
    """
    Autonomous user story generator.
    """

    def generate_user_stories(
        self,
        features: List[FeatureSpecification],
        personas: List[UserPersona]
    ) -> List[UserStory]:
        """
        Generates user stories and acceptance criteria from feature specifications.

        Returns:
            List of UserStory objects.
        """
        stories: List[UserStory] = []

        primary_role = personas[0].role if personas else "User"

        for feature in features:
            if feature.priority == "WONT_HAVE":
                continue

            fname = feature.feature_name

            if "Authentication" in fname:
                stories.append(UserStory(
                    actor=primary_role,
                    capability="sign up and log in securely via email or OAuth",
                    benefit="I can access my personal workspace safely",
                    acceptance_criteria=[
                        "Given valid user credentials, when submitted, then return JWT Bearer token",
                        "Given an invalid password, when submitted, then return 401 Unauthorized"
                    ],
                    epic_name="Authentication & Identity",
                    feature_name=fname
                ))
            elif "Memorization" in fname or "Quran" in fname:
                stories.append(UserStory(
                    actor="student",
                    capability="track my daily Quran memorization progress",
                    benefit="I know my improvement over time and stay motivated",
                    acceptance_criteria=[
                        "Given a completed Surah lesson, when marked done, then update progress percentage",
                        "Given daily practice, when logged, then increment streak counter"
                    ],
                    epic_name="Quran Memorization Engine",
                    feature_name=fname
                ))
            elif "Catalog" in fname or "Cart" in fname:
                stories.append(UserStory(
                    actor="buyer",
                    capability="search and add products to my shopping cart",
                    benefit="I can purchase items conveniently",
                    acceptance_criteria=[
                        "Given a product catalog, when searched by keyword, then return matching items",
                        "Given an item in cart, when checkout clicked, then prompt payment gateway"
                    ],
                    epic_name="E-Commerce Catalog",
                    feature_name=fname
                ))
            elif "AI" in fname or "Agent" in fname:
                stories.append(UserStory(
                    actor="user",
                    capability="interact with an autonomous AI tutor assistant",
                    benefit="I get instant personalized guidance and feedback",
                    acceptance_criteria=[
                        "Given a user prompt, when submitted, then return AI streaming response",
                        "Given a query, when processed, then record token usage telemetry"
                    ],
                    epic_name="AI Autonomous Intelligence",
                    feature_name=fname
                ))
            else:
                stories.append(UserStory(
                    actor=primary_role.lower(),
                    capability=f"manage my items using {fname}",
                    benefit="I can fulfill my goals effectively",
                    acceptance_criteria=[
                        "Given valid input, when saved, then reflect changes immediately in UI",
                        "Given network outage, when offline, then cache changes locally"
                    ],
                    epic_name="Core Domain Workspace",
                    feature_name=fname
                ))

        return stories
