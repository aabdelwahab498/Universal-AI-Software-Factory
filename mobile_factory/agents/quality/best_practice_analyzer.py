"""
Flutter Best Practice Analyzer (v1.0.0)
Analyzes Flutter framework patterns, state management signals, widget structures, and async handling patterns.
"""

from __future__ import annotations
from typing import List, Dict, Any
from mobile_factory.agents.quality.models import QualityFinding
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider


class FlutterBestPracticeAnalyzer:
    """Analyzer evaluating framework best practices for Flutter applications."""

    def analyze_flutter_practices(
        self,
        knowledge_provider: SemanticKnowledgeProvider
    ) -> List[QualityFinding]:
        """Evaluates framework signals, state management, and async patterns."""
        findings: List[QualityFinding] = []
        signals = set(knowledge_provider.get_framework_signals())
        classes = knowledge_provider.get_classes()

        # 1. State Management Signal Check
        if not signals:
            findings.append(QualityFinding(
                rule_id="MISSING_STATE_MANAGEMENT_SIGNAL",
                severity="WARNING",
                message="No modern Flutter state management signals (Riverpod, BLoC, Freezed) detected across the codebase.",
                affected_components=[],
                evidence=["Zero framework annotations detected"]
            ))

        # 2. Async Handling Pattern Check
        for name, info in classes.items():
            for method in info.methods:
                if method.is_async and (not method.return_type or method.return_type.name == "void"):
                    findings.append(QualityFinding(
                        rule_id="ASYNC_VOID_METHOD",
                        severity="WARNING",
                        message=f"Async method '{method.name}' in '{name}' returns 'void' instead of 'Future<void>'. This prevents proper error handling.",
                        affected_components=[name],
                        evidence=[f"Method '{method.name}' returns void"]
                    ))

        return findings
