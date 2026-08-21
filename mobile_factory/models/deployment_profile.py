"""
Deployment Profile Models (v1.0.0)
Defines build artifacts, Fastlane configurations, and deployment target profiles.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List


@dataclass
class BuildArtifact:
    """Represents a compiled native mobile binary artifact (APK, AAB, IPA)."""

    platform: str  # android, ios
    artifact_type: str  # APK, AAB, IPA
    file_path: str
    size_bytes: int = 0
    build_number: str = "1.0.0+1"

    def to_dict(self) -> Dict[str, Any]:
        """Serializes build artifact to dictionary."""
        return {
            "platform": self.platform,
            "artifact_type": self.artifact_type,
            "file_path": self.file_path,
            "size_bytes": self.size_bytes,
            "build_number": self.build_number
        }


@dataclass
class DeploymentProfile:
    """Represents deployment configurations for App Store, Google Play, and Firebase App Distribution."""

    target_platform: str  # android, ios
    track: str = "internal"  # internal, alpha, beta, production
    fastlane_env: Dict[str, str] = field(default_factory=dict)
    artifacts: List[BuildArtifact] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes deployment profile to dictionary."""
        return {
            "target_platform": self.target_platform,
            "track": self.track,
            "artifacts_count": len(self.artifacts)
        }
