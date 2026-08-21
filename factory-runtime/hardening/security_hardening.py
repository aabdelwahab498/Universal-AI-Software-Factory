# factory-runtime/hardening/security_hardening.py
"""Security Hardening - Agent Identity, Secret Masking & Audit Logging."""

from __future__ import annotations
import os
import re
import uuid
import time
import json
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class AuditLogEntry:
    entry_id: str
    agent_id: str
    agent_role: str
    action: str
    resource: str
    status: str  # ALLOWED, DENIED
    redacted_output: str
    tenant_id: str = "TNT-DEFAULT"
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entry_id": self.entry_id,
            "agent_id": self.agent_id,
            "agent_role": self.agent_role,
            "action": self.action,
            "resource": self.resource,
            "status": self.status,
            "redacted_output": self.redacted_output,
            "tenant_id": self.tenant_id,
            "timestamp": self.timestamp
        }


class SecurityHardeningEngine:
    """Enforces RBAC tool access control, redacts secrets in outputs, and maintains audit trails."""

    SECRET_PATTERNS = [
        r"sk-[a-zA-Z0-9_-]{20,}",
        r"AIzaSy[a-zA-Z0-9_-]{20,}",
        r"(?i)api[_-]?key\s*[:=]\s*['\"]?([a-zA-Z0-9_\-]{16,})['\"]?",
        r"(?i)secret[_-]?key\s*[:=]\s*['\"]?([a-zA-Z0-9_\-]{16,})['\"]?",
        r"(?i)key\s*[:=]\s*['\"]?([a-zA-Z0-9_\-]{16,})['\"]?",
        r"(?i)password\s*[:=]\s*['\"]?([^\s'\"}]{6,})['\"]?",
        r"(?i)bearer\s+([a-zA-Z0-9_\-\.]{20,})"
    ]

    ROLE_PERMISSIONS: Dict[str, List[str]] = {
        "product_analyst": ["read_file", "write_prd", "search_docs"],
        "solution_architect": ["read_file", "write_architecture", "adr_recorder"],
        "backend_engineer": ["read_file", "create_file", "modify_file", "execute_terminal"],
        "frontend_engineer": ["read_file", "create_file", "modify_file"],
        "qa_engineer": ["read_file", "execute_terminal", "run_tests"],
        "security_reviewer": ["read_file", "security_scan", "audit_code"]
    }

    def __init__(self, audit_log_path: Optional[str] = None) -> None:
        if not audit_log_path:
            base_dir = Path(__file__).resolve().parent.parent.parent / "factory-engineering" / "data" / "logs"
            base_dir.mkdir(parents=True, exist_ok=True)
            audit_log_path = str(base_dir / "security_audit.jsonl")

        self.audit_log_path = Path(audit_log_path)

    def mask_secrets(self, text: str) -> str:
        if not text:
            return text
        masked = text
        for pat in self.SECRET_PATTERNS:
            def _redact_match(m):
                full = m.group(0)
                if "=" in full:
                    key = full.split("=")[0]
                    return f"{key}=[REDACTED_SECRET]"
                elif ":" in full:
                    key = full.split(":")[0]
                    return f"{key}: [REDACTED_SECRET]"
                return "[REDACTED_SECRET]"
            masked = re.sub(pat, _redact_match, masked)
        return masked

    def authorize_agent_action(self, agent_role: str, action: str) -> bool:
        allowed_actions = self.ROLE_PERMISSIONS.get(agent_role.lower(), [])
        return (action.lower() in allowed_actions) or ("*" in allowed_actions)

    def log_audit_event(
        self,
        agent_id: str,
        agent_role: str,
        action: str,
        resource: str,
        status: str,
        output_text: str = "",
        tenant_id: str = "TNT-DEFAULT"
    ) -> AuditLogEntry:
        entry_id = f"sec-{uuid.uuid4().hex[:8]}"
        redacted = self.mask_secrets(output_text[:500])

        entry = AuditLogEntry(
            entry_id=entry_id,
            agent_id=agent_id,
            agent_role=agent_role.lower(),
            action=action,
            resource=resource,
            status=status.upper(),
            redacted_output=redacted,
            tenant_id=tenant_id
        )

        try:
            with open(self.audit_log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry.to_dict()) + "\n")
        except Exception:
            pass

        return entry

    def get_audit_events(self, tenant_id: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        events: List[Dict[str, Any]] = []
        if not os.path.exists(self.audit_log_path):
            return events

        tid = tenant_id.strip() if tenant_id else None
        try:
            with open(self.audit_log_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
                for line in reversed(lines):
                    line_str = line.strip()
                    if not line_str:
                        continue
                    try:
                        data = json.loads(line_str)
                        rec_tid = data.get("tenant_id", "TNT-DEFAULT")
                        if tid is not None and rec_tid not in (tid, "TNT-SYSTEM"):
                            continue
                        events.append(data)
                        if len(events) >= limit:
                            break
                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass
        return events
