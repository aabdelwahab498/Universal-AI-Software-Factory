"""
Code Change Verification System (v1.0.0)
Compares SemanticProjectModel instances before and after transformation to discover added/removed classes, modified inheritance, and dependency diffs.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.validation.models import SemanticChangeReport


class BeforeAfterComparator:
    """Comparator discovering added, removed, and modified classes between project models."""

    def compare_models(
        self,
        before: SemanticProjectModel,
        after: SemanticProjectModel
    ) -> Dict[str, Any]:
        """Compares before and after models returning structural difference dict."""
        before_classes = set(before.classes.keys())
        after_classes = set(after.classes.keys())

        added = sorted(list(after_classes - before_classes))
        removed = sorted(list(before_classes - after_classes))

        return {
            "added_classes": added,
            "removed_classes": removed,
            "before_count": len(before_classes),
            "after_count": len(after_classes)
        }


class SemanticDiffAnalyzer:
    """Analyzer discovering dependency and inheritance diffs between before/after models."""

    def analyze_semantic_diff(
        self,
        before: SemanticProjectModel,
        after: SemanticProjectModel
    ) -> SemanticChangeReport:
        """Constructs a SemanticChangeReport capturing structural, inheritance, and dependency differences."""
        comparator = BeforeAfterComparator()
        diff = comparator.compare_models(before, after)

        before_deps = {(d.source_uri, d.target_uri) for d in before.dependency_relations}
        after_deps = {(d.source_uri, d.target_uri) for d in after.dependency_relations}
        changed_deps = [{"source": s, "target": t} for (s, t) in sorted(list(after_deps - before_deps))]

        before_inher = {(r.source_class, r.target_class, r.relation_type) for r in before.inheritance_relations}
        after_inher = {(r.source_class, r.target_class, r.relation_type) for r in after.inheritance_relations}
        changed_inher = [{"source": s, "target": t, "type": rel} for (s, t, rel) in sorted(list(after_inher - before_inher))]

        return SemanticChangeReport(
            added_classes=diff["added_classes"],
            removed_classes=diff["removed_classes"],
            changed_dependencies=changed_deps,
            changed_inheritance=changed_inher,
            changed_public_apis=[]
        )


class ChangeVerificationEngine:
    """Engine orchestrating before/after model comparison and semantic change diff generation."""

    def __init__(self, diff_analyzer: Optional[SemanticDiffAnalyzer] = None) -> None:
        self.diff_analyzer = diff_analyzer or SemanticDiffAnalyzer()

    def verify_changes(
        self,
        before: SemanticProjectModel,
        after: SemanticProjectModel
    ) -> SemanticChangeReport:
        """Verifies transformation changes and returns SemanticChangeReport."""
        return self.diff_analyzer.analyze_semantic_diff(before, after)
