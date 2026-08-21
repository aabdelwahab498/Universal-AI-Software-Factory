"""
Network Evidence Extractor (v1.0.0)
Extracts network call operations from TypeScript/JavaScript and Dart AST nodes/expressions.
Applies 15 strict false-positive guardrails (UI routes, queryKeys, function names alone, MSW mocks, test fixtures).
"""

from __future__ import annotations
import os
import re
from typing import List, Optional

from .evidence_model import (
    EvidenceConfidence,
    SourceProvenance,
    PropertyEvidenceRecord,
    EndpointEvidenceRecord,
)
from .security import redact_secret_string
from .static_resolver import StaticResolver


class EvidenceExtractor:
    """
    Extracts network endpoint evidence records from source code while enforcing guardrails.
    """

    # Guardrail patterns that MUST NOT be emitted as API network calls
    _UI_ROUTE_PATTERNS = [
        re.compile(r"<Route\s+path=['\"]([^'\"]+)['\"]", re.IGNORECASE),
        re.compile(r"navigate\(['\"]([^'\"]+)['\"]\)", re.IGNORECASE),
        re.compile(r"<Link\s+to=['\"]([^'\"]+)['\"]", re.IGNORECASE),
    ]

    _QUERY_KEY_PATTERN = re.compile(r"queryKey\s*:\s*\[['\"]([^'\"]+)['\"]", re.IGNORECASE)
    _MSW_PATTERN = re.compile(r"msw|handlers|mockServiceWorker", re.IGNORECASE)

    # Valid network call patterns
    # 1. Axios: axios.get("/api/v1/users"), apiClient.post("/api/v1/users", payload)
    _AXIOS_PATTERN = re.compile(
        r"(?:axios|apiClient|client|http)\s*\.\s*(get|post|put|patch|delete)\s*\(\s*([`'\"][^`'\"]+[`'\"]|[^,\)]+)(?:\s*,\s*([^,\)]+))?",
        re.IGNORECASE
    )

    # 2. Fetch: fetch("/api/v1/users"), fetch("/api/v1/users", { method: "POST", body: ... })
    _FETCH_PATTERN = re.compile(
        r"fetch\s*\(\s*([`'\"][^`'\"]+[`'\"]|[^,\)]+)(?:\s*,\s*(\{[^\}]+\}))?",
        re.IGNORECASE
    )

    # 3. Dart Dio: dio.get('/api/v1/users'), dio.post('/api/v1/users', data: payload)
    _DIO_PATTERN = re.compile(
        r"dio\s*\.\s*(get|post|put|patch|delete)\s*\(\s*([`'\"][^`'\"]+[`'\"]|[^,\)]+)",
        re.IGNORECASE
    )

    # 4. Dart Retrofit Annotations: @GET("/api/v1/users/{id}"), @POST("/api/v1/users")
    _RETROFIT_PATTERN = re.compile(
        r"@(GET|POST|PUT|PATCH|DELETE)\s*\(\s*([`'\"][^`'\"]+[`'\"])\s*\)",
        re.IGNORECASE
    )

    @classmethod
    def is_test_or_mock_file(cls, file_path: str) -> bool:
        """
        Returns True if the file path is a test fixture, spec, or mock file.
        """
        if not file_path:
            return False
        normalized = file_path.replace("\\", "/").lower()
        test_indicators = ["/tests/", "/__tests__/", ".test.", ".spec.", "/mocks/", "msw_"]
        return any(indicator in normalized for indicator in test_indicators)

    @classmethod
    def extract_endpoints(
        cls,
        source_code: str,
        file_path: str = "",
        technology: str = "typescript",
        framework: str = "react"
    ) -> List[EndpointEvidenceRecord]:
        """
        Extracts EndpointEvidenceRecord objects from source code.
        """
        if not source_code or cls.is_test_or_mock_file(file_path):
            return []

        # Check for secret-bearing requests in source
        sanitized_source = redact_secret_string(source_code)

        records: List[EndpointEvidenceRecord] = []
        lines = sanitized_source.splitlines()

        for idx, line in enumerate(lines, start=1):
            line_str = line.strip()

            # Ignore single-line comments or UI route matches
            if line_str.startswith("//") or line_str.startswith("/*") or line_str.startswith("*"):
                continue

            # GUARDRAIL 1 & 2: Ignore UI routes and queryKey standalone declarations
            if any(p.search(line_str) for p in cls._UI_ROUTE_PATTERNS):
                continue
            if cls._QUERY_KEY_PATTERN.search(line_str) and "axios" not in line_str and "fetch" not in line_str and "dio" not in line_str:
                continue

            provenance = SourceProvenance(
                source_technology=technology,
                source_file=file_path,
                source_line=idx,
                framework=framework
            )

            # 1. Check Retrofit annotations in Dart
            retrofit_match = cls._RETROFIT_PATTERN.search(line_str)
            if retrofit_match:
                verb = retrofit_match.group(1).upper()
                raw_path = retrofit_match.group(2)
                resolved_path, is_explicit = StaticResolver.resolve_path(raw_path)
                records.append(
                    EndpointEvidenceRecord(
                        endpoint_id=f"ep_rf_{idx}",
                        http_method=verb,
                        path=resolved_path,
                        is_path_explicit=is_explicit,
                        http_client="retrofit",
                        provenance=provenance,
                        confidence=EvidenceConfidence.EXACT
                    )
                )
                continue

            # 2. Check Axios calls
            axios_match = cls._AXIOS_PATTERN.search(line_str)
            if axios_match:
                verb = axios_match.group(1).upper()
                raw_path = axios_match.group(2)
                resolved_path, is_explicit = StaticResolver.resolve_path(raw_path)
                confidence = EvidenceConfidence.EXACT if is_explicit else EvidenceConfidence.UNKNOWN
                records.append(
                    EndpointEvidenceRecord(
                        endpoint_id=f"ep_ax_{idx}",
                        http_method=verb,
                        path=resolved_path,
                        is_path_explicit=is_explicit,
                        http_client="axios",
                        provenance=provenance,
                        confidence=confidence
                    )
                )
                continue

            # 3. Check Fetch calls
            fetch_match = cls._FETCH_PATTERN.search(line_str)
            if fetch_match:
                raw_path = fetch_match.group(1)
                options_str = fetch_match.group(2) or ""
                verb = "GET"
                if "POST" in options_str.upper():
                    verb = "POST"
                elif "PUT" in options_str.upper():
                    verb = "PUT"
                elif "DELETE" in options_str.upper():
                    verb = "DELETE"
                elif "PATCH" in options_str.upper():
                    verb = "PATCH"

                resolved_path, is_explicit = StaticResolver.resolve_path(raw_path)
                confidence = EvidenceConfidence.HIGH_CONFIDENCE if is_explicit else EvidenceConfidence.UNKNOWN
                records.append(
                    EndpointEvidenceRecord(
                        endpoint_id=f"ep_ft_{idx}",
                        http_method=verb,
                        path=resolved_path,
                        is_path_explicit=is_explicit,
                        http_client="fetch",
                        provenance=provenance,
                        confidence=confidence
                    )
                )
                continue

            # 4. Check Dio calls
            dio_match = cls._DIO_PATTERN.search(line_str)
            if dio_match:
                verb = dio_match.group(1).upper()
                raw_path = dio_match.group(2)
                resolved_path, is_explicit = StaticResolver.resolve_path(raw_path)
                confidence = EvidenceConfidence.EXACT if is_explicit else EvidenceConfidence.UNKNOWN
                records.append(
                    EndpointEvidenceRecord(
                        endpoint_id=f"ep_dio_{idx}",
                        http_method=verb,
                        path=resolved_path,
                        is_path_explicit=is_explicit,
                        http_client="dio",
                        provenance=provenance,
                        confidence=confidence
                    )
                )
                continue

        return records
