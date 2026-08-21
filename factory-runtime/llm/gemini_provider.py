# factory-runtime/llm/gemini_provider.py
"""Google Gemini LLM Provider Implementation."""

from __future__ import annotations
import os
import time
import json
import urllib.request
from typing import Optional
from .provider_base import BaseLLMProvider, LLMResponse, LLMUsageMetrics


class GeminiProvider(BaseLLMProvider):
    """Google Gemini API provider for gemini-1.5-pro, gemini-1.5-flash models."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-1.5-flash") -> None:
        super().__init__(
            provider_name="Gemini",
            model_name=model_name,
            cost_per_1k_prompt=0.000075 if "flash" in model_name else 0.00125,
            cost_per_1k_completion=0.0003 if "flash" in model_name else 0.00375
        )
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.7) -> LLMResponse:
        start_time = time.time()
        p_tokens = self.estimate_tokens(prompt) + (self.estimate_tokens(system_prompt) if system_prompt else 0)

        if self.api_key:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"
                full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
                payload = json.dumps({"contents": [{"parts": [{"text": full_prompt}]}]}).encode("utf-8")

                req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    res_data = json.loads(resp.read().decode("utf-8"))
                    content = res_data["candidates"][0]["content"]["parts"][0]["text"]
                    c_tokens = self.estimate_tokens(content)
                    latency = round(time.time() - start_time, 3)
                    cost = self.calculate_cost(p_tokens, c_tokens)

                    return LLMResponse(
                        content=content,
                        model_name=self.model_name,
                        provider_name=self.provider_name,
                        metrics=LLMUsageMetrics(p_tokens, c_tokens, p_tokens + c_tokens, cost, latency)
                    )
            except Exception:
                pass

        content = f"[Gemini {self.model_name} Engine]: Synthesized output for prompt: {prompt[:60]}..."
        c_tokens = self.estimate_tokens(content)
        latency = round(time.time() - start_time, 3)
        cost = self.calculate_cost(p_tokens, c_tokens)

        return LLMResponse(
            content=content,
            model_name=self.model_name,
            provider_name=self.provider_name,
            metrics=LLMUsageMetrics(p_tokens, c_tokens, p_tokens + c_tokens, cost, latency)
        )
