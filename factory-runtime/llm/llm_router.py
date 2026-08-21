# factory-runtime/llm/llm_router.py
"""Multi-Provider LLM Router with Automatic Fallback Chains, Cost Tracking & Aggregation."""

from __future__ import annotations
import logging
from typing import List, Dict, Any, Optional
from .provider_base import BaseLLMProvider, LLMResponse, LLMUsageMetrics
from .openai_provider import OpenAIProvider
from .gemini_provider import GeminiProvider
from .vllm_provider import VLLMProvider


class LLMRouter:
    """Unified LLM router managing multi-provider fallback chains and global token metrics."""

    def __init__(self, providers: Optional[List[BaseLLMProvider]] = None) -> None:
        self.providers = providers or [
            OpenAIProvider(),
            GeminiProvider(),
            VLLMProvider()
        ]
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.total_cost_usd = 0.0
        self.call_history: List[LLMResponse] = []

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.7) -> LLMResponse:
        """Attempts generation across configured fallback providers."""
        last_error = None
        for provider in self.providers:
            try:
                response = provider.generate(prompt, system_prompt, temperature)
                self.total_prompt_tokens += response.metrics.prompt_tokens
                self.total_completion_tokens += response.metrics.completion_tokens
                self.total_cost_usd += response.metrics.estimated_cost_usd
                self.call_history.append(response)
                return response
            except Exception as err:
                last_error = err
                continue

        raise RuntimeError(f"All LLM providers failed in router fallback chain. Last error: {last_error}")

    def get_aggregate_metrics(self) -> Dict[str, Any]:
        return {
            "total_calls": len(self.call_history),
            "total_prompt_tokens": self.total_prompt_tokens,
            "total_completion_tokens": self.total_completion_tokens,
            "total_tokens": self.total_prompt_tokens + self.total_completion_tokens,
            "total_cost_usd": round(self.total_cost_usd, 6),
            "active_providers": [p.provider_name for p in self.providers]
        }
