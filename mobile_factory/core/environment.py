"""
Mobile Factory Environment Profile (v1.0.0)
Defines host system environment profiles, tool paths, and environment variable bindings.
"""

from __future__ import annotations
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, Optional


@dataclass
class EnvironmentProfile:
    """Represents host execution environment variables, SDK paths, and system capabilities."""

    python_version: str = field(default_factory=lambda: sys.version.split()[0])
    os_platform: str = field(default_factory=lambda: sys.platform)
    user_home: Path = field(default_factory=lambda: Path.home())
    working_directory: Path = field(default_factory=Path.cwd)
    flutter_sdk_path: Optional[Path] = None
    dart_sdk_path: Optional[Path] = None
    android_home: Optional[Path] = None
    env_vars: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def discover(cls) -> EnvironmentProfile:
        """Discovers host environment SDK locations and environment variables."""
        env = dict(os.environ)
        flutter_path = Path(env["FLUTTER_ROOT"]) if "FLUTTER_ROOT" in env else None
        dart_path = Path(env["DART_SDK"]) if "DART_SDK" in env else None
        android_path = Path(env["ANDROID_HOME"]) if "ANDROID_HOME" in env else None

        return cls(
            flutter_sdk_path=flutter_path,
            dart_sdk_path=dart_path,
            android_home=android_path,
            env_vars=env
        )

    def to_dict(self) -> Dict[str, Any]:
        """Serializes environment profile to dictionary."""
        return {
            "python_version": self.python_version,
            "os_platform": self.os_platform,
            "working_directory": str(self.working_directory),
            "has_flutter_sdk": self.flutter_sdk_path is not None,
            "has_dart_sdk": self.dart_sdk_path is not None,
            "has_android_home": self.android_home is not None
        }
