# factory-runtime/llm/provider_base.py
"""LLM Provider Base Interface, Token Counting, and Cost Tracker."""

from __future__ import annotations
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class LLMUsageMetrics:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0
    latency_seconds: float = 0.0


@dataclass
class LLMResponse:
    content: str
    model_name: str
    provider_name: str
    metrics: LLMUsageMetrics
    finish_reason: str = "stop"


class BaseLLMProvider(ABC):
    """Abstract base class for all LLM inference providers."""

    def __init__(self, provider_name: str, model_name: str, cost_per_1k_prompt: float, cost_per_1k_completion: float) -> None:
        self.provider_name = provider_name
        self.model_name = model_name
        self.cost_per_1k_prompt = cost_per_1k_prompt
        self.cost_per_1k_completion = cost_per_1k_completion

    def calculate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        prompt_cost = (prompt_tokens / 1000.0) * self.cost_per_1k_prompt
        completion_cost = (completion_tokens / 1000.0) * self.cost_per_1k_completion
        return round(prompt_cost + completion_cost, 6)

    def estimate_tokens(self, text: str) -> int:
        """Heuristic token estimation: ~4 chars per token."""
        if not text:
            return 0
        return max(1, len(text) // 4)

    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.7) -> LLMResponse:
        pass
