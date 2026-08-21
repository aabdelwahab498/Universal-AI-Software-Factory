"""
Architecture Selector Engine (v1.0.0)
Selects and justifies architectural styles: Clean Architecture, Vertical Slice, DDD,
Hexagonal, Onion, CQRS, Event Driven, Modular Monolith, Microservices, Serverless, Hybrid.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.architecture_engine.models import RequirementSpec, ArchitectureDecision


class ArchitectureSelector:
    """
    Autonomous architectural pattern selection engine.
    """

    def select_architecture(self, spec: RequirementSpec) -> ArchitectureDecision:
        """
        Determines the optimal architectural style and provides decision justification.

        Returns:
            ArchitectureDecision object.
        """
        domain_type = spec.domain_type.upper()
        scale = spec.target_scale.upper()

        if domain_type in ["MICROSERVICES", "ENTERPRISE"] or scale == "ENTERPRISE":
            style = "Microservices + Event Driven + CQRS"
            reasoning = "High scale, multi-team boundaries, and independent deployment requirements favor Microservices with CQRS."
            advantages = [
                "Independent service deployment and scaling",
                "Strict domain boundary isolation via Event Bus",
                "High fault tolerance and resilient service failover"
            ]
            tradeoffs = ["Increased operational complexity", "Distributed data consistency (Eventual Consistency)"]
            risks = ["Network latency overhead", "Distributed tracing overhead"]
            alternatives = ["Modular Monolith", "Hexagonal Architecture"]

        elif domain_type in ["AI_SAAS", "ERP"]:
            style = "Clean Architecture + CQRS"
            reasoning = "Complex business logic and AI prompt execution require strict separation of concerns via Clean Architecture and CQRS."
            advantages = [
                "Decoupled core domain logic from UI and External Services",
                "Separate Read/Write query paths for optimized performance",
                "High unit and integration testability"
            ]
            tradeoffs = ["Slightly higher initial boilerplate code"]
            risks = ["Over-engineering for simple queries"]
            alternatives = ["Vertical Slice", "Onion Architecture"]

        else:
            style = "Clean Architecture + DDD"
            reasoning = "Provides maximal maintainability, testability, and enterprise-grade modularity for general web/mobile backends."
            advantages = [
                "Clear separation of Presentation, Application, Domain, and Infrastructure layers",
                "Domain-Driven Design entity protection",
                "Framework and UI independence"
            ]
            tradeoffs = ["Layer mapping overhead (DTO to Entity)"]
            risks = ["Rigid adherence to layering without pragmatism"]
            alternatives = ["Vertical Slice Architecture", "Modular Monolith"]

        return ArchitectureDecision(
            architecture_style=style,
            reasoning=reasoning,
            advantages=advantages,
            tradeoffs=tradeoffs,
            risks=risks,
            alternatives=alternatives
        )
