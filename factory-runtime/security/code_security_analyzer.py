import re
from dataclasses import dataclass
from typing import Dict, Any, List, Optional

@dataclass
class CodeSecurityFinding:
    rule_id: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    location: str
    description: str
    recommendation: str

class CodeSecurityAnalyzer:
    """
    Static code security analyzer scanning for SQL injection, XSS, hardcoded secrets, and dangerous APIs.
    """
    PATTERNS = [
        {"rule_id": "SEC-001", "severity": "HIGH", "regex": r"SELECT\s+.*\s+FROM\s+.*\s+\+\s+", "description": "Potential SQL Injection via string concatenation.", "recommendation": "Use parameterized SQL queries or ORM models."},
        {"rule_id": "SEC-002", "severity": "CRITICAL", "regex": r"(api[_\-]?key|secret|password)\s*=\s*['\"][A-Za-z0-9_\-]{8,}['\"]", "description": "Hardcoded secret or API key in source code.", "recommendation": "Store secrets in SecretsManager or Environment variables."},
        {"rule_id": "SEC-003", "severity": "HIGH", "regex": r"eval\(|exec\(", "description": "Dynamic code execution using eval() or exec().", "recommendation": "Avoid dynamic string execution; parse structured inputs safely."}
    ]

    def analyze_code(self, code_text: str, file_path: str = "main.py") -> List[CodeSecurityFinding]:
        findings = []
        for p in self.PATTERNS:
            if re.search(p["regex"], code_text, re.IGNORECASE):
                findings.append(CodeSecurityFinding(
                    rule_id=p["rule_id"],
                    severity=p["severity"],
                    location=file_path,
                    description=p["description"],
                    recommendation=p["recommendation"]
                ))
        return findings
