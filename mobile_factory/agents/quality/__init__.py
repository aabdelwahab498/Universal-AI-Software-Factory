"""
Flutter Quality Intelligence Agent Package (v1.0.0)
Exposes FlutterQualityAgent, QualityRuleEngine, FlutterBestPracticeAnalyzer, QualityScoreCalculator, and quality domain models.
"""

from __future__ import annotations

from mobile_factory.agents.quality.models import (
    QualityFinding,
    QualityRecommendation,
    QualityScore,
    QualityAnalysisRequest,
    QualityAnalysisResult,
    QualityReport,
)
from mobile_factory.agents.quality.rule_engine import QualityRuleEngine
from mobile_factory.agents.quality.best_practice_analyzer import FlutterBestPracticeAnalyzer
from mobile_factory.agents.quality.scoring_calculator import QualityScoreCalculator
from mobile_factory.agents.quality.quality_agent import FlutterQualityAgent

__all__ = [
    "QualityFinding",
    "QualityRecommendation",
    "QualityScore",
    "QualityAnalysisRequest",
    "QualityAnalysisResult",
    "QualityReport",
    "QualityRuleEngine",
    "FlutterBestPracticeAnalyzer",
    "QualityScoreCalculator",
    "FlutterQualityAgent",
]
