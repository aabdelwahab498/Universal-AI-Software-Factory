"""
Feature Prioritization Engine (v1.0.0)
Generates and prioritizes features using MoSCoW methodology (MUST_HAVE, SHOULD_HAVE, COULD_HAVE, WONT_HAVE).
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.product_intelligence.models import FeatureSpecification


class FeaturePrioritizationEngine:
    """
    Autonomous feature generation and MoSCoW prioritization engine.
    """

    def generate_features(
        self,
        idea_prompt: str,
        functional_reqs: List[str]
    ) -> List[FeatureSpecification]:
        """
        Generates and prioritizes feature specifications using MoSCoW framework.

        Returns:
            List of FeatureSpecification objects.
        """
        idea_lower = idea_prompt.lower()
        features: List[FeatureSpecification] = []

        # 1. MUST HAVE (Core Foundation)
        features.append(FeatureSpecification(
            feature_name="User Authentication & Profile Management",
            description="Secure OAuth2/JWT authentication, user registration, and profile management.",
            user_value="High - Required for security and user workspace isolation",
            priority="MUST_HAVE",
            complexity="LOW",
            dependencies=[]
        ))

        features.append(FeatureSpecification(
            feature_name="Core Entity Workspace Dashboard",
            description="Interactive dashboard listing domain entities with search, filtering, and CRUD operations.",
            user_value="High - Primary user interface for core task execution",
            priority="MUST_HAVE",
            complexity="MEDIUM",
            dependencies=["User Authentication & Profile Management"]
        ))

        # Domain Specific Must Haves
        if "quran" in idea_lower or "education" in idea_lower:
            features.append(FeatureSpecification(
                feature_name="Memorization & Audio Recitation Tracker",
                description="Track daily Quran memorization progress with audio recitation playback.",
                user_value="High - Core learning capability for students and teachers",
                priority="MUST_HAVE",
                complexity="MEDIUM",
                dependencies=["Core Entity Workspace Dashboard"]
            ))
            features.append(FeatureSpecification(
                feature_name="Parental Progress Dashboard",
                description="Real-time progress reports and attendance tracking for parents.",
                user_value="High - Key decision maker value proposition",
                priority="SHOULD_HAVE",
                complexity="MEDIUM",
                dependencies=["Memorization & Audio Recitation Tracker"]
            ))
            features.append(FeatureSpecification(
                feature_name="AI Quran Tutor Assistant",
                description="Interactive AI voice/chat assistant offering real-time Tajweed guidance.",
                user_value="High - Core differentiator for personalized learning",
                priority="SHOULD_HAVE",
                complexity="HIGH",
                dependencies=["Memorization & Audio Recitation Tracker"]
            ))
        elif "marketplace" in idea_lower:
            features.append(FeatureSpecification(
                feature_name="Product Catalog & Cart Management",
                description="Browse seller product inventory, search filters, and cart checkout.",
                user_value="High - Essential marketplace functionality",
                priority="MUST_HAVE",
                complexity="MEDIUM",
                dependencies=["User Authentication & Profile Management"]
            ))
            features.append(FeatureSpecification(
                feature_name="Payment Gateway Integration",
                description="Stripe / PayPal payment processing and order confirmation.",
                user_value="High - Transaction monetization",
                priority="MUST_HAVE",
                complexity="MEDIUM",
                dependencies=["Product Catalog & Cart Management"]
            ))
        elif "ai" in idea_lower:
            features.append(FeatureSpecification(
                feature_name="Autonomous Agent Execution Pipeline",
                description="Async LLM prompt execution, vector search RAG gateway, and token metering.",
                user_value="High - Core AI engine capability",
                priority="MUST_HAVE",
                complexity="HIGH",
                dependencies=["User Authentication & Profile Management"]
            ))

        # 2. COULD HAVE & WONT HAVE
        features.append(FeatureSpecification(
            feature_name="Custom Theme & Dark Mode",
            description="UI customization with accessible light and dark themes.",
            user_value="Medium - Enhanced user experience",
            priority="COULD_HAVE",
            complexity="LOW",
            dependencies=[]
        ))

        features.append(FeatureSpecification(
            feature_name="Legacy Third-Party Data Exporter",
            description="Export data into outdated proprietary file formats.",
            user_value="Low - Non-essential legacy requirement",
            priority="WONT_HAVE",
            complexity="HIGH",
            dependencies=[]
        ))

        return features
