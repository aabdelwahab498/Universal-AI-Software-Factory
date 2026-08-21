# tests/test_factory_production_runtime.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.4 - Production Runtime Engine."""

import sys
import os
import unittest
import tempfile
from pathlib import Path

# Add factory-runtime and workspace root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
corp_dir = workspace_dir / "factory-corporation"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(corp_dir) not in sys.path:
    sys.path.insert(0, str(corp_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from execution.persistent_store import PersistentExecutionStore
from execution.agent_worker import ExecutableAgentWorker
from execution.execution_engine import FactoryExecutionEngine
from llm.provider_base import BaseLLMProvider, LLMResponse, LLMUsageMetrics
from llm.openai_provider import OpenAIProvider
from llm.gemini_provider import GeminiProvider
from llm.vllm_provider import VLLMProvider
from llm.llm_router import LLMRouter
from api.schemas import CreateProjectRequest
from api import app, create_project, execute_project, get_project_status, get_execution, list_agents, health_check


class TestFactoryProductionRuntime(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test_runtime.db")
        self.store = PersistentExecutionStore(db_path=self.db_path)
        self.engine = FactoryExecutionEngine(store=self.store)

    def tearDown(self):
        try:
            self.tmp_dir.cleanup()
        except Exception:
            pass

    def test_persistent_store(self):
        proj = self.store.save_project("p-100", "Mishkat AI", "Quranic voice analytics")
        self.assertEqual(proj["status"], "CREATED")

        retrieved = self.store.get_project("p-100")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["name"], "Mishkat AI")

        exec_rec = self.store.create_execution("e-100", "p-100")
        self.assertEqual(exec_rec["status"], "QUEUED")

        self.store.update_execution("e-100", "COMPLETED", logs=["Done"])
        exec_fetched = self.store.get_execution("e-100")
        self.assertEqual(exec_fetched["status"], "COMPLETED")
        self.assertIn("Done", exec_fetched["logs"])

    def test_agent_worker(self):
        def sample_worker(payload: dict) -> dict:
            return {"result": f"processed {payload.get('input')}"}

        worker = ExecutableAgentWorker("TestWorker", "Testing", sample_worker)
        res = worker.execute({"input": "sample_data"})
        self.assertEqual(res.status, "SUCCESS")
        self.assertEqual(res.output_payload["result"], "processed sample_data")
        self.assertGreaterEqual(res.latency_seconds, 0.0)

    def test_execution_engine_flow(self):
        proj = self.store.save_project("p-200", "SaaS Automation", "Workflow automation")
        exec_res = self.engine.trigger_execution("p-200")
        self.assertEqual(exec_res["status"], "COMPLETED")
        self.assertGreater(len(exec_res["logs"]), 3)

        updated_proj = self.store.get_project("p-200")
        self.assertEqual(updated_proj["status"], "COMPLETED")

    def test_llm_providers_and_router(self):
        openai_p = OpenAIProvider(model_name="gpt-4o-mini")
        gemini_p = GeminiProvider(model_name="gemini-1.5-flash")
        vllm_p = VLLMProvider()

        router = LLMRouter(providers=[openai_p, gemini_p, vllm_p])
        res = router.generate("Generate FastAPI endpoint", system_prompt="You are an expert dev.")

        self.assertIsNotNone(res.content)
        self.assertIn(res.provider_name, ["OpenAI", "Gemini", "vLLM Local"])

        metrics = router.get_aggregate_metrics()
        self.assertEqual(metrics["total_calls"], 1)
        self.assertGreater(metrics["total_tokens"], 0)

    def test_api_endpoints(self):
        # 1. Health check
        hc = health_check()
        self.assertEqual(hc["status"], "HEALTHY")
        self.assertEqual(hc["version"], "0.20.4")

        # 2. List agents
        agents = list_agents()
        self.assertGreater(len(agents), 0)

        # 3. Create project endpoint
        req = CreateProjectRequest(name="API Test Proj", vision="Test vision", domain="Enterprise SaaS")
        p_res = create_project(req)
        p_id = p_res["project_id"]
        self.assertEqual(p_res["status"], "CREATED")

        # 4. Get project status
        status_res = get_project_status(p_id)
        self.assertEqual(status_res["name"], "API Test Proj")

        # 5. Execute project endpoint
        exec_res = execute_project(p_id)
        self.assertIn(exec_res["status"], ["COMPLETED", "FAILED"])
        e_id = exec_res["execution_id"]

        # 6. Get execution endpoint
        e_fetched = get_execution(e_id)
        self.assertEqual(e_fetched["execution_id"], e_id)


if __name__ == "__main__":
    unittest.main()
