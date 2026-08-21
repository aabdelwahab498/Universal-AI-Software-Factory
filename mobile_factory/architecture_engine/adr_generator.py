"""
ADR Generator (v1.0.0)
Generates Architecture Decision Records (ADRs): Title, Status, Decision, Context,
Alternatives, Pros, Cons, Tradeoffs, Consequences, and Recommendation.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.architecture_engine.models import (
    RequirementSpec, ArchitectureDecision, TechStackDecision, ADRRecord
)


class ADRGenerator:
    """
    Autonomous Architecture Decision Record (ADR) generator.
    """

    def generate_adrs(
        self,
        spec: RequirementSpec,
        arch_decision: ArchitectureDecision,
        tech_stack: List[TechStackDecision]
    ) -> List[ADRRecord]:
        """
        Generates ADR records for key architectural and technical choices.

        Returns:
            List of ADRRecord objects.
        """
        adrs: List[ADRRecord] = []

        # 1. Architecture Style ADR
        adrs.append(ADRRecord(
            adr_id="ADR-001",
            title=f"Adoption of {arch_decision.architecture_style} for {spec.system_name}",
            status="ACCEPTED",
            decision=f"Adopt {arch_decision.architecture_style} as the primary system architecture.",
            context=f"The application requires scalability, maintainability, and clean separation of core business domain logic.",
            alternatives=arch_decision.alternatives,
            pros=arch_decision.advantages,
            cons=arch_decision.tradeoffs,
            tradeoffs=arch_decision.tradeoffs,
            consequences="Ensures long-term maintainability and high testability across backend services.",
            recommendation=f"Proceed with {arch_decision.architecture_style} implementation."
        ))

        # 2. Tech Stack ADRs
        for idx, tech in enumerate(tech_stack, start=2):
            adrs.append(ADRRecord(
                adr_id=f"ADR-{idx:03d}",
                title=f"Selection of {tech.selected_technology} for {tech.category}",
                status="ACCEPTED",
                decision=f"Select {tech.selected_technology} for {tech.category}.",
                context=tech.reasoning,
                alternatives=tech.alternatives,
                pros=[f"Optimal performance and ecosystem support for {tech.category}"],
                cons=["Operational learning curve if team is unaccustomed"],
                tradeoffs=["Compatibility vs ecosystem lock-in"],
                consequences=f"Provides stable foundation for {tech.category}.",
                recommendation=f"Integrate {tech.selected_technology} into factory pipeline."
            ))

        return adrs
