"""
Mobile Factory Metadata & Version Infrastructure (v1.0.0)
Defines factory build metadata, semver comparison utilities, and version management services.
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Dict, Any, List, Tuple
from mobile_factory.core.constants import FACTORY_NAME, FACTORY_VERSION, FACTORY_BUILD_NUMBER


@dataclass
class FactoryMetadata:
    """Represents versioning, capability flags, build identifiers, and author information."""

    factory_name: str = FACTORY_NAME
    version: str = FACTORY_VERSION
    build_number: str = FACTORY_BUILD_NUMBER
    authors: List[str] = field(default_factory=lambda: ["Universal AI Software Factory"])
    capabilities: List[str] = field(default_factory=lambda: [
        "CLEAN_ARCHITECTURE",
        "RIVERPOD_STATE_MANAGEMENT",
        "BLOC_STATE_MANAGEMENT",
        "DIO_RETROFIT_NETWORKING",
        "MATERIAL_3_UI",
        "GOROUTER_NAVIGATION"
    ])

    def to_dict(self) -> Dict[str, Any]:
        """Serializes factory metadata to dictionary."""
        return {
            "factory_name": self.factory_name,
            "version": self.version,
            "build_number": self.build_number,
            "authors": self.authors,
            "capabilities": self.capabilities
        }


class VersionManager:
    """Utility engine for parsing, comparing, and validating Semantic Versioning strings."""

    @staticmethod
    def parse_semver(version_str: str) -> Tuple[int, int, int]:
        """Parses a semantic version string into major, minor, patch integers."""
        clean_str = re.sub(r"[^\d.]", "", version_str.split("+")[0])
        parts = [int(p) for p in clean_str.split(".") if p.isdigit()]
        while len(parts) < 3:
            parts.append(0)
        return (parts[0], parts[1], parts[2])

    @classmethod
    def is_compatible(cls, current_version: str, required_bound: str) -> bool:
        """Evaluates whether current_version satisfies required_bound expression."""
        if not required_bound or required_bound == "*":
            return True
        curr = cls.parse_semver(current_version)
        if ">=" in required_bound:
            min_ver_str = required_bound.split(">=")[1].split()[0]
            min_ver = cls.parse_semver(min_ver_str)
            return curr >= min_ver
        return True
