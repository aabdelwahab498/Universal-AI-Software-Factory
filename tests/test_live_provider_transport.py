"""
Tests for Live LLM Provider Transport Boundary (v0.19.1 Step 4.1).
Validates OpenAIDriver, GeminiDriver, ProviderRouter live vs mock execution modes,
error classification taxonomy, credential safety, and generated AI FastAPI router integration.
"""

from __future__ import annotations
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
import urllib.error

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from mobile_factory.code_generation.models import DomainEntity, DomainEntityField
from factory_ai.fastapi_generator import FastAPICodeGenerator
from providers.drivers.openai_driver import OpenAIDriver
from providers.drivers.gemini_driver import GeminiDriver
from providers.provider_router import ProviderRouter


class TestLiveProviderTransport(unittest.IsolatedAsyncioTestCase):

    async def test_openai_driver_default_mock_mode(self):
        driver = OpenAIDriver()
        res = await driver.chat([{"role": "user", "content": "Hello OpenAI"}])
        self.assertEqual(res["status"], "SUCCESS")
        self.assertEqual(res["provider_id"], "openai")
        self.assertIn("Response: 'Hello OpenAI'", res["content"])
        self.assertIn("usage", res)
        self.assertEqual(res["metadata"]["mode"], "mock")

    async def test_gemini_driver_default_mock_mode(self):
        driver = GeminiDriver()
        res = await driver.chat([{"role": "user", "content": "Hello Gemini"}])
        self.assertEqual(res["status"], "SUCCESS")
        self.assertEqual(res["provider_id"], "gemini")
        self.assertIn("Response: 'Hello Gemini'", res["content"])
        self.assertIn("usage", res)
        self.assertEqual(res["metadata"]["mode"], "mock")

    async def test_openai_live_mode_missing_credentials_returns_unavailable(self):
        with patch.dict(os.environ, {}, clear=True):
            driver = OpenAIDriver()
            res = await driver.chat([{"role": "user", "content": "Test Live"}], mode="live")
            self.assertEqual(res["status"], "PROVIDER_UNAVAILABLE")
            self.assertEqual(res["metadata"]["credential_present"], False)
            self.assertIn("unavailable", res["error"].lower())

    async def test_gemini_live_mode_missing_credentials_returns_unavailable(self):
        with patch.dict(os.environ, {}, clear=True):
            driver = GeminiDriver()
            res = await driver.chat([{"role": "user", "content": "Test Live"}], mode="live")
            self.assertEqual(res["status"], "PROVIDER_UNAVAILABLE")
            self.assertEqual(res["metadata"]["credential_present"], False)
            self.assertIn("unavailable", res["error"].lower())

    async def test_openai_live_mode_success_http_mock(self):
        mock_response_body = '{"choices": [{"message": {"content": "Live OpenAI Answer"}}], "usage": {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}}'
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test-secret-key-12345"}):
            driver = OpenAIDriver()
            with patch.object(driver, "_execute_http_request", return_value=(mock_response_body, 200)):
                res = await driver.chat([{"role": "user", "content": "What is AI?"}], mode="live")
                self.assertEqual(res["status"], "SUCCESS")
                self.assertEqual(res["content"], "Live OpenAI Answer")
                self.assertEqual(res["metadata"]["credential_present"], True)
                # Verify secret safety: raw API key must not be exposed in result dictionary
                self.assertNotIn("sk-test-secret-key-12345", str(res))

    async def test_gemini_live_mode_success_http_mock(self):
        mock_response_body = '{"candidates": [{"content": {"parts": [{"text": "Live Gemini Answer"}]}}], "usageMetadata": {"promptTokenCount": 12, "candidatesTokenCount": 8, "totalTokenCount": 20}}'
        with patch.dict(os.environ, {"GEMINI_API_KEY": "gemini-secret-key-9999"}):
            driver = GeminiDriver()
            with patch.object(driver, "_execute_http_request", return_value=(mock_response_body, 200)):
                res = await driver.chat([{"role": "user", "content": "Explain gravity"}], mode="live")
                self.assertEqual(res["status"], "SUCCESS")
                self.assertEqual(res["content"], "Live Gemini Answer")
                self.assertEqual(res["metadata"]["credential_present"], True)
                self.assertNotIn("gemini-secret-key-9999", str(res))

    async def test_openai_live_mode_authentication_error(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-invalid-key"}):
            driver = OpenAIDriver()
            err = urllib.error.HTTPError("https://api.openai.com", 401, "Unauthorized", {}, None)
            with patch.object(driver, "_execute_http_request", side_effect=err):
                res = await driver.chat([{"role": "user", "content": "Test Auth"}], mode="live")
                self.assertEqual(res["status"], "AUTHENTICATION_ERROR")
                self.assertEqual(res["metadata"]["error_type"], "AUTHENTICATION_ERROR")

    async def test_openai_live_mode_rate_limited(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test-key"}):
            driver = OpenAIDriver()
            err = urllib.error.HTTPError("https://api.openai.com", 429, "Rate Limit Exceeded", {}, None)
            with patch.object(driver, "_execute_http_request", side_effect=err):
                res = await driver.chat([{"role": "user", "content": "Test Rate"}], mode="live")
                self.assertEqual(res["status"], "RATE_LIMITED")

    async def test_provider_router_invocation_with_mode(self):
        router = ProviderRouter()
        res = await router.invoke_provider(prompt="Test prompt", mode="mock")
        self.assertEqual(res["status"], "SUCCESS")
        self.assertIn("content", res)

    def test_factory_ai_generator_fastapi_router_template(self):
        gen = FastAPICodeGenerator()
        entity = DomainEntity(entity_name="Product", fields=[DomainEntityField(field_name="title", field_type="string")])
        files = gen.generate_fastapi_project("AIApp", [entity])
        ai_router_file = next((f for f in files if "ai_agent_router.py" in f.path), None)
        self.assertIsNotNone(ai_router_file)
        self.assertIn("mode: str = \"mock\"", ai_router_file.content)
        self.assertIn("ProviderRouter", ai_router_file.content)


if __name__ == "__main__":
    unittest.main()
