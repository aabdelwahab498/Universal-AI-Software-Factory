"""
FileClassifier Component (v1.0.0)
Classifies files into domain categories (source, test, config, asset, documentation, native platform).
"""

from __future__ import annotations
from enum import Enum, auto
from pathlib import Path
from typing import Dict, Any


class FileCategory(Enum):
    """Categories of files within a mobile project tree."""
    SOURCE_DART = "SOURCE_DART"
    TEST_DART = "TEST_DART"
    MANIFEST_CONFIG = "MANIFEST_CONFIG"
    ASSET_IMAGE = "ASSET_IMAGE"
    ASSET_FONT = "ASSET_FONT"
    ASSET_DATA = "ASSET_DATA"
    NATIVE_ANDROID = "NATIVE_ANDROID"
    NATIVE_IOS = "NATIVE_IOS"
    DOCUMENTATION = "DOCUMENTATION"
    UNKNOWN = "UNKNOWN"


class FileClassifier:
    """Classifier component categorizing files based on path, extension, and location."""

    def classify_file(self, relative_path: Path) -> FileCategory:
        """Classifies a relative file path into a FileCategory enum."""
        parts = [p.lower() for p in relative_path.parts]
        ext = relative_path.suffix.lower()

        # Config files
        if relative_path.name in ["pubspec.yaml", "analysis_options.yaml", "melos.yaml", "build.yaml"]:
            return FileCategory.MANIFEST_CONFIG

        # Documentation
        if ext in [".md", ".txt", ".pdf"] or "doc" in parts:
            return FileCategory.DOCUMENTATION

        # Native Platform files
        if "android" in parts:
            return FileCategory.NATIVE_ANDROID
        if "ios" in parts:
            return FileCategory.NATIVE_IOS

        # Dart source & test files
        if ext == ".dart":
            if "test" in parts or "integration_test" in parts or relative_path.name.endswith("_test.dart"):
                return FileCategory.TEST_DART
            return FileCategory.SOURCE_DART

        # Assets
        if ext in [".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp"]:
            return FileCategory.ASSET_IMAGE
        if ext in [".ttf", ".otf", ".woff", ".woff2"]:
            return FileCategory.ASSET_FONT
        if ext in [".json", ".yaml", ".yml", ".env", ".db"]:
            return FileCategory.ASSET_DATA

        return FileCategory.UNKNOWN
