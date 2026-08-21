"""
Client Source Analyzer (v1.0.0)
Main entrypoint orchestrating language detection, static resolution, security redaction,
and evidence extraction from client source files and directories into APIEvidenceRecord objects.
"""

from __future__ import annotations
import os
from typing import List

from .evidence_model import APIEvidenceRecord, EvidenceConfidence, SourceProvenance
from .evidence_extractor import EvidenceExtractor
from .language_detector import LanguageDetector
from .security import redact_secret_string


class ClientSourceAnalyzer:
    """
    Main Client Source Analyzer entrypoint.
    """

    def analyze_source(self, source_code: str, file_path: str = "") -> APIEvidenceRecord:
        """
        Parses a single source file content and returns an APIEvidenceRecord.
        """
        sanitized_code = redact_secret_string(source_code or "")
        tech, framework = LanguageDetector.detect(file_path, sanitized_code)

        provenance = SourceProvenance(
            source_technology=tech,
            source_file=file_path,
            framework=framework
        )

        endpoints = EvidenceExtractor.extract_endpoints(
            source_code=sanitized_code,
            file_path=file_path,
            technology=tech,
            framework=framework
        )

        overall_confidence = EvidenceConfidence.EXACT if endpoints else EvidenceConfidence.UNKNOWN

        return APIEvidenceRecord(
            record_id=f"rec_{os.path.basename(file_path) if file_path else 'inline'}",
            client_technology=f"{tech}_{framework}",
            provenance=provenance,
            endpoints=endpoints,
            properties=[],
            confidence=overall_confidence,
            warnings=[]
        )

    def analyze_directory(self, directory_path: str) -> List[APIEvidenceRecord]:
        """
        Scans a directory recursively and analyzes all supported client source files.
        """
        records: List[APIEvidenceRecord] = []
        if not os.path.exists(directory_path):
            return records

        ignored_dirs = [".git", "node_modules", ".venv", "dist", "build", ".dart_tool"]

        for root, dirs, files in os.walk(directory_path):
            dirs[:] = [d for d in dirs if d not in ignored_dirs]
            for file in files:
                if file.endswith((".ts", ".tsx", ".js", ".jsx", ".dart")):
                    full_path = os.path.join(root, file)
                    if EvidenceExtractor.is_test_or_mock_file(full_path):
                        continue
                    try:
                        with open(full_path, "r", encoding="utf-8") as f:
                            content = f.read()
                            rec = self.analyze_source(content, full_path)
                            if rec.endpoints:
                                records.append(rec)
                    except Exception:
                        pass
        return records
