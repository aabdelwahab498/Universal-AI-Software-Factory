"""
Flutter Architecture Validation Layer (v1.0.0)
Validates architecture layer boundaries, checks Clean Architecture rules, and detects dependency direction regressions.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
from mobile_factory.validation.models import ArchitectureValidationResult


class LayerViolationDetector:
    """Detector engine evaluating layer boundary violations."""

    def detect_violations(self, provider: SemanticKnowledgeProvider) -> List[Dict[str, Any]]:
        """Scans semantic graph for illegal dependency directions across Clean Architecture layers."""
        violations: List[Dict[str, Any]] = []

        domain_nodes = {n.name for n in provider.get_layer_nodes("DOMAIN")}
        pres_nodes = {n.name for n in provider.get_layer_nodes("PRESENTATION")}
        data_nodes = {n.name for n in provider.get_layer_nodes("DATA")}

        # 1. DOMAIN_DEPENDS_ON_PRESENTATION
        for dom in domain_nodes:
            deps = provider.get_dependencies_for(dom)
            bad_pres = [d for d in deps if d in pres_nodes]
            if bad_pres:
                violations.append({
                    "rule_id": "DOMAIN_DEPENDS_ON_PRESENTATION",
                    "source": dom,
                    "targets": bad_pres,
                    "severity": "ERROR",
                    "message": f"Domain entity '{dom}' illegally depends on Presentation component(s): {bad_pres}."
                })

        # 2. PRESENTATION_DIRECT_DATA_ACCESS
        for pres in pres_nodes:
            deps = provider.get_dependencies_for(pres)
            bad_data = [d for d in deps if d in data_nodes and d.endswith(("Impl", "ApiClient", "Dao"))]
            if bad_data:
                violations.append({
                    "rule_id": "PRESENTATION_DIRECT_DATA_ACCESS",
                    "source": pres,
                    "targets": bad_data,
                    "severity": "WARNING",
                    "message": f"Presentation UI '{pres}' directly accesses Data implementation(s): {bad_data}."
                })

        return violations


class DependencyBoundaryValidator:
    """Validator evaluating layer boundaries."""

    def __init__(self, detector: Optional[LayerViolationDetector] = None) -> None:
        self.detector = detector or LayerViolationDetector()

    def validate_boundaries(self, provider: SemanticKnowledgeProvider) -> List[Dict[str, Any]]:
        """Evaluates boundary violations using LayerViolationDetector."""
        return self.detector.detect_violations(provider)


class ArchitectureRegressionValidator:
    """Consolidated architecture regression validator verifying post-transformation architecture scores."""

    def __init__(self, boundary_validator: Optional[DependencyBoundaryValidator] = None) -> None:
        self.boundary_validator = boundary_validator or DependencyBoundaryValidator()

    def validate_architecture(self, provider: SemanticKnowledgeProvider) -> ArchitectureValidationResult:
        """Validates semantic model for architectural regression."""
        violations = self.boundary_validator.validate_boundaries(provider)

        conf_score = provider.get_architecture_confidence().score
        has_error_violations = any(v.get("severity") == "ERROR" for v in violations)

        status = "FAIL" if has_error_violations else "PASS"

        return ArchitectureValidationResult(
            status=status,
            violations=violations,
            clean_architecture_score=conf_score
        )
