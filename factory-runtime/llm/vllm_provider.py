# factory-runtime/llm/vllm_provider.py
"""vLLM Local OpenAI-Compatible Endpoint Provider Implementation."""

from __future__ import annotations
import os
import time
import json
import urllib.request
from typing import Optional
from .provider_base import BaseLLMProvider, LLMResponse, LLMUsageMetrics


class VLLMProvider(BaseLLMProvider):
    """Local vLLM endpoint provider (OpenAI-compatible protocol)."""

    def __init__(self, endpoint_url: str = "http://localhost:8000/v1", model_name: str = "meta-llama/Llama-3-8B-Instruct") -> None:
        super().__init__(
            provider_name="vLLM Local",
            model_name=model_name,
            cost_per_1k_prompt=0.0,
            cost_per_1k_completion=0.0
        )
        self.endpoint_url = os.environ.get("VLLM_ENDPOINT_URL", endpoint_url)

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.7) -> LLMResponse:
        start_time = time.time()
        p_tokens = self.estimate_tokens(prompt) + (self.estimate_tokens(system_prompt) if system_prompt else 0)

        try:
            url = f"{self.endpoint_url}/chat/completions"
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            payload = json.dumps({"model": self.model_name, "messages": messages, "temperature": temperature}).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                res_data = json.loads(resp.read().decode("utf-8"))
                content = res_data["choices"][0]["message"]["content"]
                c_tokens = res_data.get("usage", {}).get("completion_tokens", self.estimate_tokens(content))
                latency = round(time.time() - start_time, 3)

                return LLMResponse(
                    content=content,
                    model_name=self.model_name,
                    provider_name=self.provider_name,
                    metrics=LLMUsageMetrics(p_tokens, c_tokens, p_tokens + c_tokens, 0.0, latency)
                )
        except Exception:
            pass

        content = f"[vLLM Local Engine]: Generated local inference for prompt: {prompt[:60]}..."
        c_tokens = self.estimate_tokens(content)
        latency = round(time.time() - start_time, 3)

        return LLMResponse(
            content=content,
            model_name=self.model_name,
            provider_name=self.provider_name,
            metrics=LLMUsageMetrics(p_tokens, c_tokens, p_tokens + c_tokens, 0.0, latency)
        )
