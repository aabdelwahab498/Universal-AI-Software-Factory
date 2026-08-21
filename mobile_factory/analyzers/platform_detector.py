"""
PlatformDetector Component (v1.0.0)
Detects supported native mobile and desktop target platforms (Android, iOS, Web, Windows, macOS, Linux).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Any


@dataclass
class PlatformSummary:
    """Summary profile of detected target native platform build folders."""

    supported_platforms: List[str] = field(default_factory=list)
    has_android: bool = False
    has_ios: bool = False
    has_web: bool = False
    has_windows: bool = False
    has_macos: bool = False
    has_linux: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Serializes platform summary to dictionary."""
        return {
            "supported_platforms": self.supported_platforms,
            "has_android": self.has_android,
            "has_ios": self.has_ios,
            "has_web": self.has_web,
            "has_windows": self.has_windows,
            "has_macos": self.has_macos,
            "has_linux": self.has_linux
        }


class PlatformDetector:
    """Detector component scanning root project folders for platform build trees."""

    def detect_platforms(self, root_path: Path) -> PlatformSummary:
        """Inspects root_path subfolders to detect platform targets."""
        summary = PlatformSummary()

        if (root_path / "android").is_dir():
            summary.has_android = True
            summary.supported_platforms.append("android")

        if (root_path / "ios").is_dir():
            summary.has_ios = True
            summary.supported_platforms.append("ios")

        if (root_path / "web").is_dir():
            summary.has_web = True
            summary.supported_platforms.append("web")

        if (root_path / "windows").is_dir():
            summary.has_windows = True
            summary.supported_platforms.append("windows")

        if (root_path / "macos").is_dir():
            summary.has_macos = True
            summary.supported_platforms.append("macos")

        if (root_path / "linux").is_dir():
            summary.has_linux = True
            summary.supported_platforms.append("linux")

        return summary
