"""
AI Output Contract & Output Validator (v0.19.1 Step 4.2).
Provides deterministic schema validation, output quality verification,
security secret isolation, and canonical QualityAuditResult diagnostic mapping.
"""

from __future__ import annotations
import re
import json
import uuid
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field

from generation_quality.quality_contract import (
    QualityAuditResult,
    QualityStatus,
    QualityDiagnostic,
    DiagnosticSeverity
)


@dataclass
class AIExecutionResult:
    """Canonical AI Output Execution Result DTO."""
    task_id: str
    status: str
    provider: str
    model: str
    output: str
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    quality: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "status": self.status,
            "provider": self.provider,
            "model": self.model,
            "output": self.output,
            "error": self.error,
            "metadata": self.metadata,
            "quality": self.quality
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AIExecutionResult":
        return cls(
            task_id=data.get("task_id", f"task_{uuid.uuid4().hex[:8]}"),
            status=data.get("status", "NOT_EVALUATED"),
            provider=data.get("provider", data.get("provider_id", "unknown")),
            model=data.get("model", "unknown"),
            output=data.get("output", data.get("content", "")),
            error=data.get("error"),
            metadata=data.get("metadata", {}),
            quality=data.get("quality", {})
        )


class AIOutputValidator:
    """
    Deterministic AI Output Validation Engine.
    Enforces payload shape, required fields, secret isolation, non-empty output validation,
    and canonical QualityAuditResult integration.
    """

    SECRET_PATTERNS = [
        re.compile(r"sk-[a-zA-Z0-9_-]{20,}"),
        re.compile(r"AIzaSy[a-zA-Z0-9_-]{20,}"),
        re.compile(r"Bearer\s+[a-zA-Z0-9_\-\.]{20,}"),
        re.compile(r"api[-_]?key\s*[:=]\s*['\"]?[a-zA-Z0-9_-]{16,}['\"]?", re.IGNORECASE),
    ]

    CANONICAL_STATUSES = {
        "SUCCESS",
        "PROVIDER_UNAVAILABLE",
        "AUTHENTICATION_ERROR",
        "RATE_LIMITED",
        "TIMEOUT",
        "NETWORK_ERROR",
        "INVALID_REQUEST",
        "PROVIDER_ERROR",
        "NOT_EVALUATED"
    }

    def validate_payload(self, raw_payload: Dict[str, Any], task_id: Optional[str] = None) -> AIExecutionResult:
        tid = task_id or raw_payload.get("task_id") or f"task_{uuid.uuid4().hex[:8]}"
        provider = str(raw_payload.get("provider") or raw_payload.get("provider_id") or "unknown")
        model = str(raw_payload.get("model") or "unknown")
        status = str(raw_payload.get("status") or "NOT_EVALUATED")
        output = str(raw_payload.get("output") if "output" in raw_payload else raw_payload.get("content", ""))
        error = raw_payload.get("error")
        metadata = dict(raw_payload.get("metadata", {}))

        # Rule 1: Canonical status check
        if status not in self.CANONICAL_STATUSES:
            status = "INVALID_REQUEST"
            error = f"Unrecognized status '{raw_payload.get('status')}'"

        # Rule 2: Non-empty output check for SUCCESS
        if status == "SUCCESS" and not output.strip():
            status = "PROVIDER_ERROR"
            error = "Invalid empty output text received with status SUCCESS"

        # Rule 3: Secret leakage scan & redaction
        clean_output, output_has_secret = self._scan_and_redact(output)
        clean_error, error_has_secret = self._scan_and_redact(str(error)) if error else (None, False)
        clean_metadata, meta_has_secret = self._clean_metadata(metadata)

        has_secret = output_has_secret or error_has_secret or meta_has_secret
        if has_secret:
            output = clean_output
            error = clean_error
            metadata = clean_metadata
            if status == "SUCCESS":
                status = "PROVIDER_ERROR"
                error = "Security violation: raw secret detected in AI execution response payload"

        # Rule 4: Serialization Safety
        try:
            json.dumps(metadata)
        except (TypeError, ValueError):
            metadata = {"sanitized": True, "error": "Metadata non-serializable"}

        quality_summary = {
            "valid_schema": True,
            "secret_free": not has_secret,
            "non_empty_output": bool(output.strip()) if status == "SUCCESS" else True,
            "canonical_status": status in self.CANONICAL_STATUSES
        }

        return AIExecutionResult(
            task_id=tid,
            status=status,
            provider=provider,
            model=model,
            output=output,
            error=error,
            metadata=metadata,
            quality=quality_summary
        )

    def validate_to_quality_result(self, raw_payload: Dict[str, Any], task_id: Optional[str] = None) -> QualityAuditResult:
        exec_res = self.validate_payload(raw_payload, task_id)
        diagnostics: List[QualityDiagnostic] = []

        # Diagnostic 1: Secret Leakage
        if not exec_res.quality.get("secret_free", True):
            diagnostics.append(QualityDiagnostic(
                severity=DiagnosticSeverity.CRITICAL,
                rule_id="AI-SECURITY-001",
                message="Raw API key or secret token detected in AI execution output or metadata",
                file="ai_execution_response",
                metadata={"provider": exec_res.provider}
            ))

        # Diagnostic 2: Empty Output on SUCCESS
        raw_status = str(raw_payload.get("status", ""))
        raw_content = str(raw_payload.get("output") if "output" in raw_payload else raw_payload.get("content", ""))
        if raw_status == "SUCCESS" and not raw_content.strip():
            diagnostics.append(QualityDiagnostic(
                severity=DiagnosticSeverity.ERROR,
                rule_id="AI-OUTPUT-001",
                message="AI execution returned empty output payload with status SUCCESS",
                file="ai_execution_response",
                metadata={"provider": exec_res.provider, "model": exec_res.model}
            ))

        # Diagnostic 3: Provider Failure
        if exec_res.status in ("PROVIDER_UNAVAILABLE", "AUTHENTICATION_ERROR", "RATE_LIMITED", "TIMEOUT", "NETWORK_ERROR", "INVALID_REQUEST", "PROVIDER_ERROR"):
            diagnostics.append(QualityDiagnostic(
                severity=DiagnosticSeverity.ERROR,
                rule_id="AI-CONTRACT-001",
                message=f"Provider execution failure: {exec_res.status} - {exec_res.error or 'No error details'}",
                file="ai_execution_response",
                metadata={"status": exec_res.status, "provider": exec_res.provider, "error": exec_res.error}
            ))

        # Diagnostic 4: Valid Output Info
        if exec_res.status == "SUCCESS" and exec_res.output.strip():
            diagnostics.append(QualityDiagnostic(
                severity=DiagnosticSeverity.INFO,
                rule_id="AI-OUTPUT-004",
                message=f"Valid AI provider output from {exec_res.provider} ({exec_res.model})",
                file="ai_execution_response",
                metadata={"length": len(exec_res.output), "provider": exec_res.provider, "model": exec_res.model}
            ))

        q_status = QualityStatus.FAIL if any(d.severity in (DiagnosticSeverity.CRITICAL, DiagnosticSeverity.ERROR) for d in diagnostics) else QualityStatus.PASS

        return QualityAuditResult(
            status=q_status,
            language="python",
            framework="fastapi",
            diagnostics=diagnostics,
            checks_summary={"ai_output_pass": q_status == QualityStatus.PASS, "provider": exec_res.provider, "model": exec_res.model},
            metadata=exec_res.to_dict()
        )

    def _scan_and_redact(self, text: str) -> Tuple[str, bool]:
        if not text:
            return text, False
        has_secret = False
        clean_text = text
        for pat in self.SECRET_PATTERNS:
            if pat.search(clean_text):
                has_secret = True
                clean_text = pat.sub("[REDACTED_SECRET]", clean_text)
        return clean_text, has_secret

    def _clean_metadata(self, meta: Dict[str, Any]) -> Tuple[Dict[str, Any], bool]:
        has_secret = False
        clean_meta = {}
        for k, v in meta.items():
            if isinstance(v, str):
                c_val, found = self._scan_and_redact(v)
                if found:
                    has_secret = True
                clean_meta[k] = c_val
            elif isinstance(v, dict):
                c_dict, found = self._clean_metadata(v)
                if found:
                    has_secret = True
                clean_meta[k] = c_dict
            else:
                clean_meta[k] = v
        return clean_meta, has_secret
