"""
Product Intelligence Models (v1.0.0)
Defines ProductVision, UserPersona, UserJourney, FeatureSpecification, UserStory,
BusinessRule, ProductRequirementsDocument, and ProductAnalysisReport dataclasses.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


@dataclass
class ProductVision:
    """Product vision, target market, and strategic goals."""
    product_name: str
    problem_statement: str
    target_market: str
    business_goal: str
    success_metrics: List[str] = field(default_factory=list)
    value_proposition: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "product_name": self.product_name,
            "problem_statement": self.problem_statement,
            "target_market": self.target_market,
            "business_goal": self.business_goal,
            "success_metrics": self.success_metrics,
            "value_proposition": self.value_proposition
        }


@dataclass
class UserPersona:
    """Target user persona profile."""
    name: str
    role: str  # Primary, Secondary, Admin, Teacher, Child, Parent, etc.
    goals: List[str] = field(default_factory=list)
    frustrations: List[str] = field(default_factory=list)
    behaviors: List[str] = field(default_factory=list)
    technical_level: str = "MEDIUM"  # LOW, MEDIUM, HIGH

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "role": self.role,
            "goals": self.goals,
            "frustrations": self.frustrations,
            "behaviors": self.behaviors,
            "technical_level": self.technical_level
        }


@dataclass
class UserJourney:
    """User journey map across product lifecycle stages."""
    persona: str
    stages: List[str] = field(default_factory=list)  # Discovery -> Registration -> Onboarding -> Core Usage -> Retention -> Growth
    actions: Dict[str, List[str]] = field(default_factory=dict)
    pain_points: Dict[str, List[str]] = field(default_factory=dict)
    opportunities: Dict[str, List[str]] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "persona": self.persona,
            "stages": self.stages,
            "actions": self.actions,
            "pain_points": self.pain_points,
            "opportunities": self.opportunities
        }


@dataclass
class FeatureSpecification:
    """Feature specification with MoSCoW prioritization."""
    feature_name: str
    description: str
    user_value: str
    priority: str = "MUST_HAVE"  # MUST_HAVE, SHOULD_HAVE, COULD_HAVE, WONT_HAVE
    complexity: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    dependencies: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "feature_name": self.feature_name,
            "description": self.description,
            "user_value": self.user_value,
            "priority": self.priority,
            "complexity": self.complexity,
            "dependencies": self.dependencies
        }


@dataclass
class UserStory:
    """User story with capability, benefit, and acceptance criteria."""
    actor: str
    capability: str
    benefit: str
    acceptance_criteria: List[str] = field(default_factory=list)
    epic_name: str = "Core Functional Domain"
    feature_name: str = "General Feature"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "actor": self.actor,
            "capability": self.capability,
            "benefit": self.benefit,
            "acceptance_criteria": self.acceptance_criteria,
            "epic_name": self.epic_name,
            "feature_name": self.feature_name
        }


@dataclass
class BusinessRule:
    """Business rule and validation constraint."""
    rule_name: str
    description: str
    validation_logic: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule_name": self.rule_name,
            "description": self.description,
            "validation_logic": self.validation_logic
        }


@dataclass
class ProductRequirementsDocument:
    """Complete Product Requirements Document (PRD)."""
    vision: ProductVision
    personas: List[UserPersona] = field(default_factory=list)
    journeys: List[UserJourney] = field(default_factory=list)
    features: List[FeatureSpecification] = field(default_factory=list)
    stories: List[UserStory] = field(default_factory=list)
    rules: List[BusinessRule] = field(default_factory=list)
    risks: List[Dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "vision": self.vision.to_dict(),
            "personas_count": len(self.personas),
            "journeys_count": len(self.journeys),
            "features_count": len(self.features),
            "stories_count": len(self.stories),
            "rules_count": len(self.rules),
            "risks_count": len(self.risks)
        }


@dataclass
class ProductAnalysisReport:
    """Master product analysis and quality evaluation report."""
    prd: ProductRequirementsDocument
    completeness_score: float = 100.0
    feasibility_score: float = 100.0
    user_value_score: float = 100.0
    readiness_score: float = 100.0
    alignment_score: float = 100.0
    quality_passed: bool = True
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "product_name": self.prd.vision.product_name,
            "completeness_score": self.completeness_score,
            "feasibility_score": self.feasibility_score,
            "user_value_score": self.user_value_score,
            "readiness_score": self.readiness_score,
            "alignment_score": self.alignment_score,
            "quality_passed": self.quality_passed,
            "generated_at": self.generated_at
        }
