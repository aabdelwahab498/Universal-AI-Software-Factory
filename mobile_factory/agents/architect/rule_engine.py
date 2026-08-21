"""
Architecture Rule Engine (v1.0.0)
Evaluates Clean Architecture layer boundaries, dependency directions, and repository abstraction rules.
"""

from __future__ import annotations
from typing import List, Dict, Any
from mobile_factory.agents.architect.models import ArchitectureFinding, ArchitectureRecommendation
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider


class ArchitectureRuleEngine:
    """Rule engine evaluating architectural design rules and layer boundary constraints."""

    def evaluate_rules(
        self,
        knowledge_provider: SemanticKnowledgeProvider
    ) -> List[ArchitectureFinding]:
        """Scans semantic knowledge and returns list of ArchitectureFindings for rule violations."""
        findings: List[ArchitectureFinding] = []

        # 1. Rule 1: Domain Layer should not depend on Presentation Layer
        domain_nodes = {n.name for n in knowledge_provider.get_layer_nodes("DOMAIN")}
        pres_nodes = {n.name for n in knowledge_provider.get_layer_nodes("PRESENTATION")}

        for dom_class in domain_nodes:
            deps = knowledge_provider.get_dependencies_for(dom_class)
            bad_deps = [d for d in deps if d in pres_nodes]
            if bad_deps:
                findings.append(ArchitectureFinding(
                    rule_id="DOMAIN_DEPENDS_ON_PRESENTATION",
                    severity="ERROR",
                    message=f"Domain entity/usecase '{dom_class}' illegally depends on Presentation component(s): {bad_deps}.",
                    affected_components=[dom_class] + bad_deps,
                    evidence=[f"Dependency from Domain ({dom_class}) to Presentation ({b})" for b in bad_deps]
                ))

        # 2. Rule 2: Presentation Layer should not directly depend on Data Layer implementations
        data_nodes = {n.name for n in knowledge_provider.get_layer_nodes("DATA")}

        for pres_class in pres_nodes:
            deps = knowledge_provider.get_dependencies_for(pres_class)
            bad_data_deps = [d for d in deps if d in data_nodes and d.endswith(("Impl", "ApiClient", "Dao", "Dto"))]
            if bad_data_deps:
                findings.append(ArchitectureFinding(
                    rule_id="PRESENTATION_DIRECT_DATA_ACCESS",
                    severity="WARNING",
                    message=f"Presentation component '{pres_class}' directly depends on Data implementation(s): {bad_data_deps}.",
                    affected_components=[pres_class] + bad_data_deps,
                    evidence=[f"Direct dependency from {pres_class} to {b}" for b in bad_data_deps]
                ))

        # 3. Rule 3: Repositories should have Domain interface abstractions
        classes = knowledge_provider.get_classes()
        for name, info in classes.items():
            if name.endswith("RepositoryImpl") or (info.file_path and "data/" in info.file_path and "repository" in name.lower()):
                has_interface = False
                for impl in info.implements_types:
                    if impl.name.endswith("Repository"):
                        has_interface = True
                        break
                if not has_interface:
                    findings.append(ArchitectureFinding(
                        rule_id="MISSING_REPOSITORY_ABSTRACTION",
                        severity="WARNING",
                        message=f"Repository implementation '{name}' does not implement a domain Repository interface.",
                        affected_components=[name],
                        evidence=[f"Class '{name}' has no implements interface ending in 'Repository'"]
                    ))

        return findings

    def generate_recommendations(
        self,
        findings: List[ArchitectureFinding]
    ) -> List[ArchitectureRecommendation]:
        """Generates actionable ArchitectureRecommendations based on discovered findings."""
        recommendations: List[ArchitectureRecommendation] = []

        for finding in findings:
            if finding.rule_id == "DOMAIN_DEPENDS_ON_PRESENTATION":
                recommendations.append(ArchitectureRecommendation(
                    title="Invert Domain-to-Presentation Dependency",
                    description="Remove presentation layer references from domain logic. Domain models must be independent of UI frameworks.",
                    priority="HIGH",
                    target_components=finding.affected_components
                ))
            elif finding.rule_id == "PRESENTATION_DIRECT_DATA_ACCESS":
                recommendations.append(ArchitectureRecommendation(
                    title="Introduce Domain UseCase / Repository Abstraction",
                    description="Decouple UI presentation controllers from data sources by injecting abstract domain interfaces.",
                    priority="HIGH",
                    target_components=finding.affected_components
                ))
            elif finding.rule_id == "MISSING_REPOSITORY_ABSTRACTION":
                recommendations.append(ArchitectureRecommendation(
                    title="Create Domain Repository Contract",
                    description="Extract an abstract interface for the repository in the domain layer to uphold Clean Architecture dependency inversion.",
                    priority="MEDIUM",
                    target_components=finding.affected_components
                ))

        return recommendations
