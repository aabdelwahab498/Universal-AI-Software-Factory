"""
Requirement Analyzer (v1.0.0)
Converts natural language human ideas into functional/non-functional requirements, business rules,
actors, constraints, and compliance requirements.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional


class RequirementAnalyzer:
    """
    Natural language requirement extraction engine.
    """

    def analyze_idea(self, idea_prompt: str) -> Dict[str, Any]:
        """
        Extracts structured requirements from natural language idea.

        Returns:
            Dict containing actors, functional/non-functional requirements, business rules, constraints, compliance.
        """
        idea_lower = idea_prompt.lower()

        actors = ["User", "Admin"]
        if "quran" in idea_lower or "education" in idea_lower or "learn" in idea_lower:
            actors = ["Child", "Parent", "Teacher", "Admin"]
        elif "marketplace" in idea_lower or "e-commerce" in idea_lower or "shop" in idea_lower:
            actors = ["Buyer", "Seller", "Admin", "DeliveryPartner"]
        elif "todo" in idea_lower or "task" in idea_lower:
            actors = ["TaskOwner", "Collaborator", "Admin"]
        elif "ai" in idea_lower or "saas" in idea_lower:
            actors = ["Subscriber", "Developer", "Admin", "AIWorkerService"]

        functional = [
            "User registration, authentication and profile setup",
            "Role-based access control and workspace management",
            "Core domain entity creation, update, and search",
            "Notification and activity log tracking"
        ]

        if "quran" in idea_lower or "education" in idea_lower:
            functional.extend([
                "Memorization tracking and recitation evaluation",
                "Tajweed interactive audio lessons",
                "Parental progress dashboard and analytics",
                "AI Quran Tutor interactive chat"
            ])
        elif "marketplace" in idea_lower:
            functional.extend([
                "Product catalog browsing and search",
                "Shopping cart and checkout integration",
                "Seller order fulfillment dashboard"
            ])
        elif "ai" in idea_lower:
            functional.extend([
                "LLM Prompt pipeline execution engine",
                "Vector embedding search index",
                "Usage metering and billing integration"
            ])

        nfr = [
            "Sub-200ms API response latency for reading domain queries",
            "99.9% Service Uptime SLA",
            "AES-256 Data Encryption at rest and TLS 1.3 in transit",
            "Responsive cross-platform mobile and web UI"
        ]

        rules = [
            "Users must be authenticated before performing write transactions",
            "All entity IDs must be valid non-empty UUIDs",
            "Role permissions must be enforced at API gateway boundary"
        ]

        constraints = [
            "Zero breaking changes across minor API versions",
            "Clean Architecture layer decoupling"
        ]

        compliance = ["GDPR"]
        if "quran" in idea_lower or "child" in idea_lower or "education" in idea_lower:
            compliance.append("COPPA (Children's Online Privacy Protection Act)")
        elif "ai" in idea_lower:
            compliance.append("EU AI Act Compliance")

        ai_requirements = []
        if "ai" in idea_lower or "tutor" in idea_lower or "agent" in idea_lower:
            ai_requirements = [
                "Async LLM inference queue pipeline",
                "Vector search RAG retrieval gateway",
                "Context window token optimization"
            ]

        return {
            "actors": actors,
            "functional_requirements": functional,
            "non_functional_requirements": nfr,
            "business_rules": rules,
            "constraints": constraints,
            "compliance": compliance,
            "ai_requirements": ai_requirements
        }
