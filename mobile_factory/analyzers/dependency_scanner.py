"""
DependencyScanner Component (v1.0.0)
Scans dependency manifests to identify state management, networking, codegen, and UI libraries.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List
from mobile_factory.analyzers.pubspec_reader import PubspecData


@dataclass
class DependencyProfile:
    """Summary profile of detected framework dependencies and reactive libraries."""

    state_management_packages: List[str] = field(default_factory=list)
    networking_packages: List[str] = field(default_factory=list)
    codegen_packages: List[str] = field(default_factory=list)
    navigation_packages: List[str] = field(default_factory=list)
    testing_packages: List[str] = field(default_factory=list)
    detected_state_management: str = "UNKNOWN"

    def to_dict(self) -> Dict[str, Any]:
        """Serializes dependency profile to dictionary."""
        return {
            "state_management_packages": self.state_management_packages,
            "networking_packages": self.networking_packages,
            "codegen_packages": self.codegen_packages,
            "navigation_packages": self.navigation_packages,
            "testing_packages": self.testing_packages,
            "detected_state_management": self.detected_state_management
        }


class DependencyScanner:
    """Scanner for classifying pubspec dependencies into functional domain categories."""

    STATE_MANAGEMENT_MAP = {
        "flutter_riverpod": "RIVERPOD",
        "hooks_riverpod": "RIVERPOD",
        "riverpod": "RIVERPOD",
        "flutter_bloc": "BLOC",
        "bloc": "BLOC",
        "cubit": "CUBIT",
        "provider": "PROVIDER",
        "get": "GETX",
        "mobx": "MOBX"
    }

    NETWORKING_PACKAGES = {"dio", "http", "graphql", "retrofit"}
    CODEGEN_PACKAGES = {"build_runner", "freezed", "json_serializable", "riverpod_generator"}
    NAVIGATION_PACKAGES = {"go_router", "auto_route", "flutter_modular"}
    TESTING_PACKAGES = {"flutter_test", "mocktail", "mockito", "integration_test", "patrol"}

    def scan_dependencies(self, pubspec: PubspecData) -> DependencyProfile:
        """Categorizes all dependencies found in PubspecData."""
        profile = DependencyProfile()
        all_deps = {**pubspec.dependencies, **pubspec.dev_dependencies}

        for dep in all_deps.keys():
            dep_lower = dep.lower()
            if dep_lower in self.STATE_MANAGEMENT_MAP:
                profile.state_management_packages.append(dep)
                if profile.detected_state_management == "UNKNOWN":
                    profile.detected_state_management = self.STATE_MANAGEMENT_MAP[dep_lower]

            if dep_lower in self.NETWORKING_PACKAGES:
                profile.networking_packages.append(dep)

            if dep_lower in self.CODEGEN_PACKAGES:
                profile.codegen_packages.append(dep)

            if dep_lower in self.NAVIGATION_PACKAGES:
                profile.navigation_packages.append(dep)

            if dep_lower in self.TESTING_PACKAGES:
                profile.testing_packages.append(dep)

        return profile
