"""
Base Stack Quality Adapter (v0.19.1)
Abstract base class contract for all multi-stack quality verification adapters.
Adapters inspect generated code artifacts against stack-specific rules without generating code.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from .quality_contract import QualityAuditResult, QualityStatus


class BaseStackQualityAdapter(ABC):
    """
    Abstract interface for stack-specific quality verification adapters.
    """

    @property
    @abstractmethod
    def adapter_name(self) -> str:
        """Name of the adapter."""
        pass

    @property
    @abstractmethod
    def supported_languages(self) -> List[str]:
        """List of supported programming languages (lowercase)."""
        pass

    @property
    @abstractmethod
    def supported_frameworks(self) -> List[str]:
        """List of supported frameworks (lowercase)."""
        pass

    def supports(self, context: Any) -> bool:
        """
        Determines whether this adapter supports the given GenerationContext target.
        Matches language and framework against supported_languages and supported_frameworks.
        """
        if context is None:
            return False

        lang = getattr(context, "language", "").lower()
        backend_fw = getattr(context, "backend_framework", "").lower()
        frontend_fw = getattr(context, "frontend_framework", "").lower()

        lang_match = lang in [l.lower() for l in self.supported_languages]
        fw_match = (
            backend_fw in [f.lower() for f in self.supported_frameworks]
            or frontend_fw in [f.lower() for f in self.supported_frameworks]
        )

        return lang_match or fw_match

    @abstractmethod
    def validate(self, manifest: Dict[str, str], context: Any) -> QualityAuditResult:
        """
        Validates generated code artifacts for a target stack.
        Must return a structured QualityAuditResult.
        """
        pass
