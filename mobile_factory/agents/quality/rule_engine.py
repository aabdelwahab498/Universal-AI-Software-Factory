"""
Code Quality Rules Engine (v1.0.0)
Evaluates code complexity, large classes, method parameter sizes, circular dependencies, and duplicate responsibilities.
"""

from __future__ import annotations
from typing import List, Dict, Any, Set
from mobile_factory.agents.quality.models import QualityFinding, QualityRecommendation
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider


class QualityRuleEngine:
    """Rule engine evaluating code quality rules and structural maintainability metrics."""

    def evaluate_rules(
        self,
        knowledge_provider: SemanticKnowledgeProvider
    ) -> List[QualityFinding]:
        """Scans semantic knowledge and returns list of QualityFindings for rule violations."""
        findings: List[QualityFinding] = []
        classes = knowledge_provider.get_classes()

        # 1. Rule 1: Large Class Detection (> 10 fields or > 15 methods)
        for name, info in classes.items():
            field_count = len(info.fields)
            method_count = len(info.methods)

            if field_count > 10 or method_count > 15:
                sev = "CRITICAL" if (field_count > 20 or method_count > 30) else "WARNING"
                findings.append(QualityFinding(
                    rule_id="LARGE_CLASS",
                    severity=sev,
                    message=f"Class '{name}' is excessively large ({field_count} fields, {method_count} methods). Violates Single Responsibility Principle.",
                    affected_components=[name],
                    evidence=[f"Field count: {field_count}, Method count: {method_count}"]
                ))

        # 2. Rule 2: Large Method / Parameter Count Detection (> 5 parameters)
        for name, info in classes.items():
            for method in info.methods:
                param_count = len(method.parameters)
                if param_count > 5:
                    findings.append(QualityFinding(
                        rule_id="LARGE_METHOD_PARAMETERS",
                        severity="WARNING",
                        message=f"Method '{method.name}' in class '{name}' has excessive parameters ({param_count} parameters).",
                        affected_components=[name],
                        evidence=[f"Method '{method.name}' parameter count: {param_count}"]
                    ))

        # 3. Rule 3: Circular Dependency Detection
        circular_cycles = self._detect_circular_dependencies(knowledge_provider)
        for cycle in circular_cycles:
            findings.append(QualityFinding(
                rule_id="CIRCULAR_DEPENDENCY",
                severity="CRITICAL",
                message=f"Circular dependency cycle detected between components: {' -> '.join(cycle)}.",
                affected_components=cycle,
                evidence=[f"Cycle: {' -> '.join(cycle)}"]
            ))

        # 4. Rule 4: Unconnected Component Detection (0 dependencies and 0 dependents)
        for name in classes.keys():
            deps = knowledge_provider.get_dependencies_for(name)
            usgs = knowledge_provider.get_usages_for(name)
            if len(deps) == 0 and len(usgs) == 0 and not name.endswith(("App", "Main", "Widget")):
                findings.append(QualityFinding(
                    rule_id="UNCONNECTED_COMPONENT",
                    severity="INFO",
                    message=f"Component '{name}' has zero incoming or outgoing dependencies (potential dead code).",
                    affected_components=[name],
                    evidence=["0 dependencies, 0 usages"]
                ))

        # 5. Rule 5: Duplicate Responsibility Suffix Detection (> 3 classes with identical custom suffix)
        suffix_map: Dict[str, List[str]] = {}
        for name in classes.keys():
            if name.endswith("Controller"):
                suffix_map.setdefault("Controller", []).append(name)
            elif name.endswith("Manager"):
                suffix_map.setdefault("Manager", []).append(name)

        for suffix, names in suffix_map.items():
            if len(names) > 3:
                findings.append(QualityFinding(
                    rule_id="DUPLICATE_RESPONSIBILITY",
                    severity="WARNING",
                    message=f"Multiple components ({len(names)}) share generic suffix '{suffix}', indicating potential responsibility overlap.",
                    affected_components=names,
                    evidence=[f"Components sharing '{suffix}': {names}"]
                ))

        return findings

    def generate_recommendations(
        self,
        findings: List[QualityFinding]
    ) -> List[QualityRecommendation]:
        """Generates actionable QualityRecommendations based on discovered findings."""
        recommendations: List[QualityRecommendation] = []

        for finding in findings:
            if finding.rule_id == "LARGE_CLASS":
                recommendations.append(QualityRecommendation(
                    title="Decompose Large Class",
                    description="Split class responsibilities into smaller, cohesive service classes or use cases.",
                    priority="HIGH" if finding.severity == "CRITICAL" else "MEDIUM",
                    target_components=finding.affected_components
                ))
            elif finding.rule_id == "LARGE_METHOD_PARAMETERS":
                recommendations.append(QualityRecommendation(
                    title="Encapsulate Parameters in Data Object",
                    description="Replace long parameter lists with a strongly typed parameter object or DTO.",
                    priority="MEDIUM",
                    target_components=finding.affected_components
                ))
            elif finding.rule_id == "CIRCULAR_DEPENDENCY":
                recommendations.append(QualityRecommendation(
                    title="Break Circular Dependency Cycle",
                    description="Refactor circular references by introducing an abstract interface or event bus pattern.",
                    priority="HIGH",
                    target_components=finding.affected_components
                ))
            elif finding.rule_id == "UNCONNECTED_COMPONENT":
                recommendations.append(QualityRecommendation(
                    title="Audit Dead Code",
                    description="Verify if unconnected component is unused dead code and safe to deprecate.",
                    priority="LOW",
                    target_components=finding.affected_components
                ))

        return recommendations

    def _detect_circular_dependencies(self, provider: SemanticKnowledgeProvider) -> List[List[str]]:
        """Detects circular dependency cycles using Depth First Search (DFS)."""
        cycles: List[List[str]] = []
        classes = list(provider.get_classes().keys())
        visited: Set[str] = set()
        rec_stack: Set[str] = set()

        def dfs(node: str, path: List[str]):
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            deps = provider.get_dependencies_for(node)
            for dep in deps:
                if dep not in visited:
                    dfs(dep, path)
                elif dep in rec_stack:
                    # Found cycle
                    idx = path.index(dep)
                    cycle = path[idx:] + [dep]
                    if cycle not in cycles:
                        cycles.append(cycle)

            path.pop()
            rec_stack.remove(node)

        for c in classes:
            if c not in visited:
                dfs(c, [])

        return cycles
