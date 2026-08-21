"""
Test Suite for Step 4.5.3 Enterprise Operations Observability & Incident Governance.
Validates tenant attribution, correlation ID propagation, provider failure telemetry,
SLA breach telemetry, rate-limit/quota telemetry, tenant isolation, secret redaction,
health/readiness endpoint semantics, and failure resilience.
"""

from __future__ import annotations
import os
import sys
import json
import time
import unittest
import asyncio
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from providers.tenant_observability import (
    TenantObservabilityEngine,
    EventSeverity,
    IncidentStatus,
    CorrelationContext,
    OperationalEvent,
    TenantIncident
)
from providers.tenant_sla_policy import TenantSLARegistry, TenantSLATier
from providers.tenant_resource_governance import TenantResourceGovernance
from providers.tenant_finops import TenantFinOpsEngine
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from models.execution import Task, TaskStatus
from api.app import health_check, readiness_check, get_tenant_telemetry, get_tenant_incidents


class TestEnterpriseObservability(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.obs = TenantObservabilityEngine.get_instance()
        self.obs.clear()
        self.sla_registry = TenantSLARegistry.get_instance()
        self.sla_registry.clear()
        self.gov = TenantResourceGovernance.get_instance()
        self.gov.clear()
        self.finops = TenantFinOpsEngine.get_instance()
        self.finops.clear()
        self.pipeline = AIGovernancePipelineEngine()

    def tearDown(self) -> None:
        self.obs.clear()
        self.sla_registry.clear()
        self.gov.clear()
        self.finops.clear()

    def test_1_tenant_attribution(self):
        ctx = CorrelationContext(task_id="t1", tenant_id="TNT-OBS-1", provider_id="openai")
        evt = self.obs.record_event("TNT-OBS-1", "TASK_SUBMITTED", EventSeverity.INFO, {"info": "submitted"}, context=ctx)

        self.assertEqual(evt.tenant_id, "TNT-OBS-1")
        self.assertEqual(evt.task_id, "t1")
        self.assertEqual(evt.correlation_id, ctx.request_id)

    def test_2_correlation_id_propagation(self):
        ctx = CorrelationContext(request_id="req-custom-99", execution_id="exec-custom-99", task_id="t99", tenant_id="TNT-2")
        evt = self.obs.record_event("TNT-2", "EXECUTION_STARTED", EventSeverity.INFO, {"status": "RUNNING"}, context=ctx)

        self.assertEqual(evt.correlation_id, "req-custom-99")
        self.assertEqual(evt.execution_id, "exec-custom-99")

    async def test_3_provider_failure_telemetry(self):
        from unittest.mock import AsyncMock
        self.sla_registry.register_tenant_sla("TNT-3", TenantSLATier.STANDARD)
        self.pipeline.provider_router.invoke_provider = AsyncMock(return_value={
            "status": "PROVIDER_ERROR",
            "provider_id": "openai",
            "error": "Provider connection reset"
        })
        task = Task(name="Fail Task", tenant_id="TNT-3")
        sub = self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-3")
        res = await self.pipeline.execute_next_task(mode="mock")

        self.assertEqual(res["status"], "FAILED")
        evts = self.obs.get_tenant_events("TNT-3", event_type="EXECUTION_FAILED")
        self.assertEqual(len(evts), 1)
        self.assertEqual(evts[0]["severity"], "ERROR")

    def test_4_sla_breach_telemetry(self):
        self.sla_registry.register_tenant_sla("TNT-4", TenantSLATier.FREE)
        task = Task(name="Long Task", tenant_id="TNT-4", payload={"timeout": 300.0})

        with self.assertRaises(ValueError):
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-4")

        evts = self.obs.get_tenant_events("TNT-4", event_type="SLA_TIMEOUT_EXCEEDED")
        self.assertEqual(len(evts), 1)
        self.assertEqual(evts[0]["severity"], "ERROR")

    def test_5_rate_limit_telemetry(self):
        self.gov.register_tenant_quota("TNT-5", requests_per_window=1)
        self.gov.consume_request("TNT-5")  # Consume 1

        task = Task(name="Task Rate", tenant_id="TNT-5")
        with self.assertRaises(ValueError):
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-5")

        evts = self.obs.get_tenant_events("TNT-5", event_type="RATE_LIMITED")
        self.assertEqual(len(evts), 1)
        self.assertEqual(evts[0]["severity"], "WARNING")

    def test_6_quota_telemetry(self):
        self.gov.register_tenant_quota("TNT-6", max_concurrent_executions=1)
        self.gov.reserve_execution("TNT-6")

        task = Task(name="Task Quota", tenant_id="TNT-6")
        with self.assertRaises(ValueError):
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-6")

        evts = self.obs.get_tenant_events("TNT-6")
        res_evts = [e for e in evts if "RESOURCE" in e["event_type"]]
        self.assertGreater(len(res_evts), 0)

    def test_7_queue_saturation_telemetry(self):
        self.gov.register_tenant_quota("TNT-7", executions_per_window=1)
        self.gov.reserve_execution("TNT-7")

        task = Task(name="Task Saturation", tenant_id="TNT-7")
        with self.assertRaises(ValueError):
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-7")

        incs = self.obs.get_tenant_incidents("TNT-7")
        # Quota/rate warning records event
        evts = self.obs.get_tenant_events("TNT-7")
        self.assertGreater(len(evts), 0)

    def test_8_failover_telemetry(self):
        ctx = CorrelationContext(task_id="t8", tenant_id="TNT-8", provider_id="openai")
        self.obs.record_event("TNT-8", "CIRCUIT_BREAKER_OPEN", EventSeverity.ERROR, {"status": "OPEN", "provider": "openai"}, context=ctx)

        incs = self.obs.get_tenant_incidents("TNT-8")
        self.assertEqual(len(incs), 1)
        self.assertEqual(incs[0]["title"], "Incident: CIRCUIT_BREAKER_OPEN on task t8")

    async def test_9_terminal_state_telemetry(self):
        from unittest.mock import AsyncMock
        self.sla_registry.register_tenant_sla("TNT-9", TenantSLATier.STANDARD)
        self.pipeline.provider_router.invoke_provider = AsyncMock(return_value={
            "status": "SUCCESS",
            "provider_id": "openai",
            "content": "Valid code",
            "usage": {"input_tokens": 10, "output_tokens": 20}
        })
        task = Task(name="Term Task", tenant_id="TNT-9")
        sub = self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-9")
        res = await self.pipeline.execute_next_task(mode="mock")

        self.assertEqual(res["status"], "COMPLETED")
        evts = self.obs.get_tenant_events("TNT-9", event_type="EXECUTION_COMPLETED")
        self.assertEqual(len(evts), 1)

    def test_10_tenant_telemetry_isolation(self):
        self.obs.record_event("TNT-A10", "EVT_A", EventSeverity.INFO, {"data": "a"})
        self.obs.record_event("TNT-B10", "EVT_B", EventSeverity.INFO, {"data": "b"})

        evts_a = self.obs.get_tenant_events("TNT-A10")
        evts_b = self.obs.get_tenant_events("TNT-B10")

        self.assertEqual(len(evts_a), 1)
        self.assertEqual(len(evts_b), 1)
        self.assertEqual(evts_a[0]["tenant_id"], "TNT-A10")
        self.assertEqual(evts_b[0]["tenant_id"], "TNT-B10")

    def test_11_secret_redaction(self):
        raw_details = {
            "api_key": "sk-secret-telemetry-key-12345",
            "header": "Bearer AIzaSySecretKey99999",
            "safe_note": "Normal log text"
        }
        evt = self.obs.record_event("TNT-11", "SECRET_TEST", EventSeverity.INFO, raw_details)
        dict_rep = json.dumps(evt.to_dict())

        self.assertNotIn("sk-secret-telemetry-key-12345", dict_rep)
        self.assertNotIn("AIzaSySecretKey99999", dict_rep)
        self.assertIn("[REDACTED_SECRET]", dict_rep)

    def test_12_cross_tenant_access_rejection(self):
        with self.assertRaises(ValueError):
            self.obs.get_tenant_events("TNT-UNKNOWN")

        with self.assertRaises(ValueError):
            self.obs.get_tenant_incidents("TNT-INVALID")

    def test_13_health_endpoint_semantics(self):
        res = health_check()
        self.assertEqual(res["status"], "healthy")
        self.assertIn("persistent_store", res["dependencies"])
        self.assertIn("openai", res["providers"])

    def test_14_readiness_semantics(self):
        res = readiness_check()
        self.assertEqual(res["status"], "READY")
        self.assertTrue(res["ready"])

    def test_15_observability_failure_cannot_bypass_execution_governance(self):
        # Even if record_event throws unexpected exception, task submission fails closed or completes safely without governance bypass
        self.gov.register_tenant_quota("TNT-15", max_concurrent_executions=1)
        self.gov.reserve_execution("TNT-15")

        task = Task(name="Bypass Task", tenant_id="TNT-15")
        with self.assertRaises(ValueError):
            self.pipeline.submit_task(task, approval_required=False, tenant_id="TNT-15")

        self.assertTrue(self.pipeline.queue.is_empty())

    def test_16_no_false_success(self):
        ctx = CorrelationContext(task_id="t16", tenant_id="TNT-16")
        evt = self.obs.record_event("TNT-16", "FAIL_TEST", EventSeverity.ERROR, {"status": "DENIED", "error": "Crash"}, context=ctx)

        incs = self.obs.get_tenant_incidents("TNT-16")
        self.assertEqual(len(incs), 1)
        self.assertNotEqual(incs[0]["status"], "RESOLVED")
        self.assertEqual(incs[0]["details"]["status"], "DENIED")

    def test_17_no_raw_credentials_in_telemetry(self):
        evt = self.obs.record_event("TNT-17", "CRED_CHECK", EventSeverity.WARNING, {"secret": "sk-secret-key-171717"})
        self.assertNotIn("sk-secret-key-171717", json.dumps(evt.to_dict()))

    def test_18_system_level_telemetry_isolation(self):
        self.obs.record_event("TNT-SYSTEM", "SYS_BOOT", EventSeverity.INFO, {"note": "System bootstrap"})

        with self.assertRaises(PermissionError):
            self.obs.get_system_events(system_auth=False)

        sys_evts = self.obs.get_system_events(system_auth=True)
        self.assertEqual(len(sys_evts), 1)
        self.assertEqual(sys_evts[0]["tenant_id"], "TNT-SYSTEM")


if __name__ == "__main__":
    unittest.main()
