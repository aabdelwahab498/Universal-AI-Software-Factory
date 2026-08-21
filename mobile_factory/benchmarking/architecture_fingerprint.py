"""
Architecture Fingerprint Engine (v1.0.0)
Detects Flutter architecture patterns (CLEAN_ARCHITECTURE, MVVM, BLOC, FEATURE_FIRST, LEGACY) and computes confidence scores.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, List
from mobile_factory.benchmarking.project_profiler import FlutterProjectProfile


@dataclass
class ArchitectureFingerprint:
    """Represents detected architecture style, confidence, patterns, and evidence."""
    architecture_type: str  # CLEAN_ARCHITECTURE, MVVM, BLOC, FEATURE_FIRST, LEGACY
    confidence_score: float = 0.0
    detected_patterns: List[str] = field(default_factory=list)
    layers: List[str] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes architecture fingerprint to dictionary."""
        return {
            "architecture_type": self.architecture_type,
            "confidence_score": round(self.confidence_score, 4),
            "detected_patterns": self.detected_patterns,
            "layers": self.layers,
            "evidence": self.evidence
        }


class ArchitectureFingerprintEngine:
    """Fingerprint engine analyzing folder paths, package dependencies, and file naming conventions."""

    def fingerprint_project(
        self,
        profile: FlutterProjectProfile,
        workspace_root: Path
    ) -> ArchitectureFingerprint:
        """
        Detects Flutter architecture pattern from profile and repository layout.

        Returns:
            ArchitectureFingerprint detailing pattern matches, layers, and confidence.
        """
        folders = [f.lower() for f in profile.folders]
        deps = [d.lower() for d in profile.dependencies]

        detected_patterns: List[str] = []
        evidence: List[str] = []
        layers: List[str] = []

        clean_score = 0.0
        bloc_score = 0.0
        mvvm_score = 0.0
        feature_score = 0.0

        # Scan filenames inside lib/
        filenames: List[str] = []
        lib_dir = workspace_root / "lib"
        if lib_dir.exists():
            for p in lib_dir.rglob("*.dart"):
                filenames.append(p.name.lower())

        # Check Clean Architecture patterns
        has_domain = any("domain" in f for f in folders) or any("domain" in fn for fn in filenames)
        has_data = any("data" in f for f in folders) or any("data" in fn for fn in filenames)
        has_presentation = any("presentation" in f for f in folders) or any("presentation" in fn for fn in filenames)
        has_repo = any("repository" in f for f in folders) or any("usecase" in f for f in folders) or any("repository" in fn for fn in filenames) or any("usecase" in fn for fn in filenames)

        if has_domain and has_data and has_presentation:
            clean_score += 0.60
            layers.extend(["DOMAIN", "DATA", "PRESENTATION"])
            evidence.append("Found standard Clean Architecture layer directories (domain, data, presentation).")
        if has_repo:
            clean_score += 0.35
            evidence.append("Found repository or usecase contracts and implementations.")

        # Check BLoC patterns
        has_bloc_dep = any("flutter_bloc" in d or "bloc" in d for d in deps)
        has_bloc_folder = any("bloc" in f or "cubit" in f for f in folders)
        has_bloc_file = any("bloc.dart" in fn or "cubit.dart" in fn or "event.dart" in fn or "state.dart" in fn for fn in filenames)

        if has_bloc_dep or has_bloc_folder or has_bloc_file:
            if has_bloc_dep:
                bloc_score += 0.45
                evidence.append("Discovered flutter_bloc/bloc dependency in pubspec.")
            if has_bloc_folder or has_bloc_file:
                bloc_score += 0.45
                evidence.append("Found BLoC/Cubit event-state files or folders.")

        # Check MVVM patterns
        has_viewmodel = any("viewmodel" in f or "view_model" in f for f in folders) or any("viewmodel" in fn or "view_model" in fn for fn in filenames)
        has_views = any("views" in f or "pages" in f or "screens" in f for f in folders) or any("view.dart" in fn or "screen.dart" in fn for fn in filenames)

        if has_viewmodel and has_views:
            mvvm_score += 0.75
            layers.extend(["VIEWS", "VIEW_MODELS", "MODELS"])
            evidence.append("Found MVVM ViewModel and View directory structures.")

        # Check Feature-First patterns
        has_feature_folder = any(f.startswith("features") or "features/" in f for f in folders) or len(profile.features) >= 2
        if has_feature_folder:
            feature_score += 0.65
            evidence.append(f"Found Feature-First module layout with features: {profile.features[:3]}.")

        # Determine dominant architecture
        scores = [
            ("CLEAN_ARCHITECTURE", clean_score),
            ("BLOC", bloc_score),
            ("MVVM", mvvm_score),
            ("FEATURE_FIRST", feature_score)
        ]
        scores.sort(key=lambda x: x[1], reverse=True)
        top_arch, top_confidence = scores[0]

        if top_confidence < 0.40:
            top_arch = "LEGACY"
            top_confidence = 0.80
            evidence.append("No structured architecture pattern detected. Classified as LEGACY.")

        top_confidence = min(0.98, max(0.50, top_confidence))

        return ArchitectureFingerprint(
            architecture_type=top_arch,
            confidence_score=top_confidence,
            detected_patterns=[arch for arch, s in scores if s >= 0.40],
            layers=sorted(list(set(layers))),
            evidence=evidence
        )
