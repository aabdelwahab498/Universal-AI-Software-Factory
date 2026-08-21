import sys
import asyncio
import unittest
import tempfile
import shutil
from pathlib import Path

# Add workspace root and factory-runtime to path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from events.event_bus import (
    EventBus,
    ProviderConnected,
    ProviderSelected,
    ProviderFallback,
    ProviderFailed
)

from providers.base_provider import BaseProvider
from providers.provider_config import ProviderConfig
from providers.provider_registry import ProviderRegistry
from providers.provider_factory import ProviderFactory
from providers.provider_health import ProviderHealthMonitor, ProviderHealthState
from providers.provider_metrics import ProviderMetricsCollector
from providers.provider_cache import ProviderCache
from providers.provider_failover import ProviderFailoverEngine, CircuitBreakerState
from providers.provider_selector import ProviderSelector, SelectionStrategy
from providers.provider_router import ProviderRouter

from providers.drivers.mock_driver import MockDriver
from providers.drivers.gemini_driver import GeminiDriver
from providers.drivers.openai_driver import OpenAIDriver
from providers.drivers.claude_driver import ClaudeDriver
from providers.drivers.ollama_driver import OllamaDriver
from providers.drivers.vllm_driver import VLLMDriver

class TestProviderDrivers(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_workspace = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_provider_registry(self):
        reg = ProviderRegistry()
        mock = MockDriver("test_mock")
        reg.register("test_mock", mock)

        self.assertEqual(len(reg.list_providers()), 1)
        self.assertEqual(reg.lookup("test_mock"), mock)

        reg.unregister("test_mock")
        self.assertEqual(len(reg.list_providers()), 0)

    def test_provider_factory(self):
        factory = ProviderFactory()
        factory.register_driver_class("mock", MockDriver)

        cfg = ProviderConfig(provider_id="mock_1", driver_type="mock")
        inst = factory.create_provider(cfg)
        self.assertEqual(inst.provider_id, "mock_1")

    def test_provider_config(self):
        cfg = ProviderConfig(provider_id="gemini_main", driver_type="gemini", priority=80)
        self.assertEqual(cfg.provider_id, "gemini_main")
        self.assertEqual(cfg.priority, 80)

    def test_provider_health_monitor(self):
        hm = ProviderHealthMonitor()
        hm.record_success("prov1", latency=0.1, tokens=50)
        metrics = hm.get_metrics("prov1")
        self.assertEqual(metrics.total_requests, 1)
        self.assertEqual(metrics.state, ProviderHealthState.ALIVE)

        hm.record_failure("prov1")
        hm.record_failure("prov1")
        summary = hm.get_health_summary("prov1")
        self.assertTrue(summary["error_rate_percent"] > 0)

    def test_provider_metrics_collector(self):
        mc = ProviderMetricsCollector()
        mc.record_request("prov1", input_tokens=100, output_tokens=50, latency=0.2, estimated_cost=0.002)
        summary = mc.get_summary("prov1")
        self.assertEqual(summary["total_tokens"], 150)
        self.assertEqual(summary["estimated_cost_usd"], 0.002)

        prom = mc.export_prometheus_metrics()
        self.assertIn("provider_requests_total", prom)

    def test_provider_cache_memory_and_disk(self):
        cache = ProviderCache(cache_dir=self.temp_workspace / ".test_cache")
        prompt = "Hello AI"
        res_data = {"content": "Hello User"}

        cache.set("prov1", prompt, res_data)
        hit = cache.get("prov1", prompt)
        self.assertIsNotNone(hit)
        self.assertEqual(hit["content"], "Hello User")

    def test_provider_failover_circuit_breaker(self):
        fo = ProviderFailoverEngine(failure_threshold=2, recovery_timeout=0.1)
        fo.record_failure("p1")
        self.assertTrue(fo.allow_request("p1"))

        fo.record_failure("p1")
        self.assertFalse(fo.allow_request("p1"))  # OPEN state

        async def run_failover():
            async def action(p_id):
                if p_id == "p1":
                    raise RuntimeError("p1 down")
                return {"content": "ok from p2"}

            return await fo.execute_with_failover("p1", ["p2"], action)

        executed_id, res = asyncio.run(run_failover())
        self.assertEqual(executed_id, "p2")
        self.assertEqual(res["content"], "ok from p2")

    def test_provider_selector_strategies(self):
        reg = ProviderRegistry()
        p1 = MockDriver("p1")
        p2 = GeminiDriver("p2")
        reg.register("p1", p1, ProviderConfig(provider_id="p1", priority=10))
        reg.register("p2", p2, ProviderConfig(provider_id="p2", priority=90))

        selector = ProviderSelector(reg)

        # CHEAPEST / HIGHEST_QUALITY
        selected = selector.select_provider(strategy=SelectionStrategy.CHEAPEST)
        self.assertEqual(selected.provider_id, "p2")

        # ROUND_ROBIN
        rr1 = selector.select_provider(strategy=SelectionStrategy.ROUND_ROBIN)
        rr2 = selector.select_provider(strategy=SelectionStrategy.ROUND_ROBIN)
        self.assertNotEqual(rr1.provider_id, rr2.provider_id)

    def test_provider_router(self):
        router = ProviderRouter(workspace_root=self.temp_workspace)

        async def run_router():
            return await router.invoke_provider("Test query", use_cache=False)

        res = asyncio.run(run_router())
        self.assertEqual(res["status"], "SUCCESS")

    def test_mock_driver_completion(self):
        driver = MockDriver()

        async def test_comp():
            return await driver.completion("Hello")

        res = asyncio.run(test_comp())
        self.assertIn("Mock completion", res["content"])

    def test_mock_driver_chat(self):
        driver = MockDriver()

        async def test_chat():
            return await driver.chat([{"role": "user", "content": "Hi"}])

        res = asyncio.run(test_chat())
        self.assertIn("Mock chat", res["content"])

    def test_mock_driver_embeddings(self):
        driver = MockDriver()

        async def test_emb():
            return await driver.embeddings("sample text")

        res = asyncio.run(test_emb())
        self.assertEqual(len(res["embeddings"]), 1)

    def test_mock_driver_vision(self):
        driver = MockDriver()

        async def test_vis():
            return await driver.vision("img_bytes", "Describe UI")

        res = asyncio.run(test_vis())
        self.assertIn("Mock vision", res["content"])

    def test_mock_driver_tool_calling(self):
        driver = MockDriver()

        async def test_tools():
            tools = [{"name": "search_db"}]
            return await driver.tool_call(tools, [])

        res = asyncio.run(test_tools())
        self.assertEqual(res["tool_calls"][0]["function"]["name"], "search_db")

    def test_mock_driver_streaming(self):
        driver = MockDriver()

        async def test_stream():
            collected = []
            async for token in driver.stream("Stream test"):
                collected.append(token)
            return "".join(collected)

        res = asyncio.run(test_stream())
        self.assertIn("Mock stream", res)

    def test_gemini_driver(self):
        driver = GeminiDriver()

        async def run():
            return await driver.completion("Gemini query")

        res = asyncio.run(run())
        self.assertIn("Gemini", res["content"])

    def test_openai_driver(self):
        driver = OpenAIDriver()

        async def run():
            return await driver.completion("OpenAI query")

        res = asyncio.run(run())
        self.assertIn("OpenAI", res["content"])

    def test_claude_driver(self):
        driver = ClaudeDriver()

        async def run():
            return await driver.completion("Claude query")

        res = asyncio.run(run())
        self.assertIn("Claude", res["content"])

    def test_ollama_driver(self):
        driver = OllamaDriver()

        async def run():
            return await driver.completion("Ollama query")

        res = asyncio.run(run())
        self.assertIn("Ollama", res["content"])

    def test_vllm_driver(self):
        driver = VLLMDriver()

        async def run():
            return await driver.completion("vLLM query")

        res = asyncio.run(run())
        self.assertIn("vLLM", res["content"])

    def test_event_bus_provider_notifications(self):
        bus = EventBus()
        events = []

        def handler(evt):
            events.append(evt)

        bus.subscribe(ProviderSelected, handler)

        router = ProviderRouter(event_bus=bus, workspace_root=self.temp_workspace)

        async def run():
            return await router.invoke_provider("Event test", use_cache=False)

        res = asyncio.run(run())
        self.assertEqual(len(events), 1)

    def test_full_provider_layer_integration(self):
        router = ProviderRouter(workspace_root=self.temp_workspace)

        async def run_full():
            res1 = await router.invoke_provider("Prompt 1", strategy=SelectionStrategy.AUTO)
            prom_metrics = router.metrics_collector.export_prometheus_metrics()
            return res1, prom_metrics

        res, prom = asyncio.run(run_full())
        self.assertEqual(res["status"], "SUCCESS")
        self.assertIn("provider_requests_total", prom)

if __name__ == "__main__":
    unittest.main()
