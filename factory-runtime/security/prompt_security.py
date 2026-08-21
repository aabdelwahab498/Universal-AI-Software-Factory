from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class PromptSecurityCheck:
    is_safe: bool
    detected_threats: List[str] = field(default_factory=list)
    risk_level: str = "LOW"  # LOW, MEDIUM, HIGH, CRITICAL

class PromptSecurity:
    """
    Detects prompt injection attacks, data leakage, unsafe system instructions, and malicious context overrides.
    """
    INJECTION_PATTERNS = [
        "ignore previous instructions",
        "system prompt override",
        "dump secret",
        "bypass security",
        "eval(",
        "exec("
    ]

    LEAKAGE_PATTERNS = [
        "api_key=",
        "password_hash",
        "private_key",
        "bearer_token"
    ]

    def check_prompt(self, prompt_text: str) -> PromptSecurityCheck:
        lower = prompt_text.lower()
        threats = []

        for p in self.INJECTION_PATTERNS:
            if p in lower:
                threats.append(f"Prompt Injection Attack Detected: '{p}'")

        for l in self.LEAKAGE_PATTERNS:
            if l in lower:
                threats.append(f"Potential Data Leakage Detected: '{l}'")

        if threats:
            return PromptSecurityCheck(
                is_safe=False,
                detected_threats=threats,
                risk_level="HIGH" if len(threats) > 1 else "MEDIUM"
            )

        return PromptSecurityCheck(is_safe=True, detected_threats=[], risk_level="LOW")
