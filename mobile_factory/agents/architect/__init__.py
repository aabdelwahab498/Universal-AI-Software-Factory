"""
Flutter Architect Intelligence Agent Package (v1.0.0)
Exposes FlutterArchitectAgent, ArchitectureRuleEngine, and architecture analysis domain models.
"""

from __future__ import annotations

from mobile_factory.agents.architect.models import (
    ArchitectureFinding,
    ArchitectureRecommendation,
    ArchitectureAnalysisRequest,
    ArchitectureAnalysisResult,
    ArchitectureReport,
)
from mobile_factory.agents.architect.rule_engine import ArchitectureRuleEngine
from mobile_factory.agents.architect.architect_agent import FlutterArchitectAgent

__all__ = [
    "ArchitectureFinding",
    "ArchitectureRecommendation",
    "ArchitectureAnalysisRequest",
    "ArchitectureAnalysisResult",
    "ArchitectureReport",
    "ArchitectureRuleEngine",
    "FlutterArchitectAgent",
]
