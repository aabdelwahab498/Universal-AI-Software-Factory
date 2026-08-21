"""
Client Language & Framework Detector (v1.0.0)
Identifies source code technology (TypeScript/JavaScript, Dart) and client frameworks (React, Flutter, Axios, Dio, Lovable).
"""

from __future__ import annotations
import os
from typing import Tuple


class LanguageDetector:
    """
    Detects language and framework indicators from file extensions and source content.
    """

    @staticmethod
    def detect(file_path: str, source_code: str = "") -> Tuple[str, str]:
        """
        Returns (source_technology, framework).
        """
        ext = os.path.splitext(file_path)[1].lower() if file_path else ""

        if ext in [".ts", ".tsx", ".js", ".jsx"] or not ext:
            tech = "typescript" if ext in [".ts", ".tsx"] else "javascript"
            framework = "react"

            # Check framework indicators in content
            content_lower = source_code.lower() if source_code else ""
            if "lovable" in content_lower:
                framework = "lovable_react"
            elif "dio" in content_lower:
                framework = "dio"
            elif "axios" in content_lower:
                framework = "axios"
            elif "fetch" in content_lower:
                framework = "fetch"

            return (tech, framework)

        if ext == ".dart":
            content_lower = source_code.lower() if source_code else ""
            framework = "flutter"
            if "dio" in content_lower or "retrofit" in content_lower:
                framework = "dio"
            return ("dart", framework)

        if ext in [".cs", ".unity"]:
            return ("csharp", "unity_out_of_scope")

        if ext in [".cpp", ".h", ".unreal"]:
            return ("cpp", "unreal_out_of_scope")

        return ("unknown", "unknown")
