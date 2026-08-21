import time
import asyncio
from pathlib import Path
from typing import Dict, Any, List, Optional, AsyncGenerator

from events.event_bus import (
    EventBus,
    ProviderConnected,
    ProviderDisconnected,
    ProviderFailed,
    ProviderRecovered,
    ProviderSelected,
    ProviderFallback,
    ProviderHealthChanged
)

from .base_provider import BaseProvider
from .provider_config import ProviderConfig
from .provider_registry import ProviderRegistry
from .provider_factory import ProviderFactory
from .provider_health import ProviderHealthMonitor, ProviderHealthState
from .provider_metrics import ProviderMetricsCollector
from .provider_cache import ProviderCache
from .provider_failover import ProviderFailoverEngine
from .provider_selector import ProviderSelector, SelectionStrategy

class ProviderRouter:
    """
    Master Gateway & Facade for the Provider Drivers Layer (Runtime v0.6.0).
    Communicates strictly through BaseProvider protocols.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.registry = ProviderRegistry()
        self.factory = ProviderFactory()
        self.health_monitor = ProviderHealthMonitor()
        self.metrics_collector = ProviderMetricsCollector()
        self.cache = ProviderCache()
        self.failover = ProviderFailoverEngine()

        self._register_default_drivers()
        self.selector = ProviderSelector(self.registry, self.health_monitor)

    def _register_default_drivers(self):
        from .drivers.gemini_driver import GeminiDriver
        from .drivers.openai_driver import OpenAIDriver
        from .drivers.claude_driver import ClaudeDriver
        from .drivers.azure_openai_driver import AzureOpenAIDriver
        from .drivers.openrouter_driver import OpenRouterDriver
        from .drivers.ollama_driver import OllamaDriver
        from .drivers.vllm_driver import VLLMDriver
        from .drivers.lmstudio_driver import LMStudioDriver
        from .drivers.mock_driver import MockDriver

        self.factory.register_driver_class("gemini", GeminiDriver)
        self.factory.register_driver_class("openai", OpenAIDriver)
        self.factory.register_driver_class("claude", ClaudeDriver)
        self.factory.register_driver_class("azure_openai", AzureOpenAIDriver)
        self.factory.register_driver_class("openrouter", OpenRouterDriver)
        self.factory.register_driver_class("ollama", OllamaDriver)
        self.factory.register_driver_class("vllm", VLLMDriver)
        self.factory.register_driver_class("lmstudio", LMStudioDriver)
        self.factory.register_driver_class("mock", MockDriver)

        # Register default mock provider for runtime testing
        mock_cfg = ProviderConfig(provider_id="mock", driver_type="mock", priority=100)
        mock_inst = self.factory.create_provider(mock_cfg)
        self.registry.register("mock", mock_inst, mock_cfg)

    async def invoke_provider(
        self,
        prompt: str,
        strategy: SelectionStrategy = SelectionStrategy.AUTO,
        model_requirement: Optional[str] = None,
        use_cache: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Executes completion request with caching, failover, metrics, and health monitoring.
        """
        selected_provider = self.selector.select_provider(strategy, model_requirement)
        primary_id = selected_provider.provider_id

        await self.event_bus.publish(ProviderSelected(payload={"provider_id": primary_id, "strategy": strategy.value}))

        # Cache check
        if use_cache:
            cached_res = self.cache.get(primary_id, prompt, kwargs)
            if cached_res:
                return cached_res

        start_time = time.time()

        async def _call_action(prov_id: str) -> Dict[str, Any]:
            prov = self.registry.lookup(prov_id)
            if not prov:
                raise RuntimeError(f"Provider '{prov_id}' not found")
            return await prov.completion(prompt, **kwargs)

        fallback_candidates = [p for p in self.registry.list_providers() if p != primary_id]

        try:
            executed_id, res = await self.failover.execute_with_failover(
                primary_provider_id=primary_id,
                fallback_provider_ids=fallback_candidates,
                action_func=_call_action
            )

            latency = time.time() - start_time

            if executed_id != primary_id:
                await self.event_bus.publish(ProviderFallback(payload={"primary": primary_id, "fallback": executed_id}))

            self.health_monitor.record_success(executed_id, latency, res.get("usage", {}).get("total_tokens", 0))
            self.metrics_collector.record_request(
                executed_id,
                input_tokens=res.get("usage", {}).get("input_tokens", 0),
                output_tokens=res.get("usage", {}).get("output_tokens", 0),
                latency=latency
            )

            if use_cache:
                self.cache.set(executed_id, prompt, res, kwargs)

            return res

        except Exception as e:
            latency = time.time() - start_time
            self.health_monitor.record_failure(primary_id, latency)
            self.metrics_collector.record_request(primary_id, latency=latency, is_error=True)
            await self.event_bus.publish(ProviderFailed(payload={"provider_id": primary_id, "error": str(e)}))
            raise e

    async def stream_provider(
        self,
        prompt: str,
        strategy: SelectionStrategy = SelectionStrategy.AUTO,
        model_requirement: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        selected_provider = self.selector.select_provider(strategy, model_requirement)
        async for token in selected_provider.stream(prompt, **kwargs):
            yield token
