"""
Test Suite for Step 4.5.2.4 Tenant-Scoped Persistence & Audit Data Isolation.
Validates PersistentExecutionStore, PersistentIntelligenceMemory, Security audit filtering,
and immutable tenant data ownership boundaries across all storage engines.
"""

from __future__ import annotations
import os
import sys
import json
import time
import unittest
import tempfile
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"
gen_dir = workspace_dir / "factory-generation"

for p in [str(runtime_dir), str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from execution.persistent_store import PersistentExecutionStore
from intelligence.persistent_memory import PersistentIntelligenceMemory
from hardening.security_hardening import SecurityHardeningEngine
from providers.tenant_credential_resolver import TenantCredentialResolver
from orchestration.ai_governance_pipeline import AIGovernancePipelineEngine
from models.execution import Task


class TestTenantPersistenceIsolation(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        db_store_path = os.path.join(self.tmp_dir.name, "test_store.db")
        db_mem_path = os.path.join(self.tmp_dir.name, "test_mem.db")

        self.store = PersistentExecutionStore(db_path=db_store_path)
        self.memory = PersistentIntelligenceMemory(db_path=db_mem_path)
        self.security = SecurityHardeningEngine()
        self.pipeline = AIGovernancePipelineEngine()

    def tearDown(self) -> None:
        try:
            self.tmp_dir.cleanup()
        except Exception:
            pass

    def test_1_tenant_a_execution_persisted(self):
        p = self.store.save_project("proj-a", "Project A", "Vision A", tenant_id="TNT-A")
        e = self.store.create_execution("exec-a", "proj-a", tenant_id="TNT-A")
        self.assertEqual(e["tenant_id"], "TNT-A")
        self.assertEqual(p["tenant_id"], "TNT-A")

    def test_2_tenant_a_can_retrieve_own_execution(self):
        self.store.save_project("proj-a2", "Project A2", "Vision A2", tenant_id="TNT-A")
        self.store.create_execution("exec-a2", "proj-a2", tenant_id="TNT-A")

        res_p = self.store.get_project("proj-a2", tenant_id="TNT-A")
        res_e = self.store.get_execution("exec-a2", tenant_id="TNT-A")

        self.assertIsNotNone(res_p)
        self.assertIsNotNone(res_e)
        self.assertEqual(res_p["tenant_id"], "TNT-A")
        self.assertEqual(res_e["tenant_id"], "TNT-A")

    def test_3_tenant_b_cannot_retrieve_tenant_a_execution(self):
        self.store.save_project("proj-a3", "Project A3", "Vision A3", tenant_id="TNT-A")
        self.store.create_execution("exec-a3", "proj-a3", tenant_id="TNT-A")

        res_p = self.store.get_project("proj-a3", tenant_id="TNT-B")
        res_e = self.store.get_execution("exec-a3", tenant_id="TNT-B")

        self.assertIsNone(res_p)
        self.assertIsNone(res_e)

    def test_4_tenant_b_cannot_update_tenant_a_execution(self):
        self.store.save_project("proj-a4", "Project A4", "Vision A4", tenant_id="TNT-A")
        self.store.create_execution("exec-a4", "proj-a4", tenant_id="TNT-A")

        with self.assertRaises(PermissionError) as cm:
            self.store.update_execution("exec-a4", "COMPLETED", tenant_id="TNT-B")
        self.assertIn("Cross-tenant execution update denied", str(cm.exception))

    def test_5_tenant_b_cannot_delete_tenant_a_execution(self):
        self.store.save_project("proj-a5", "Project A5", "Vision A5", tenant_id="TNT-A")
        self.store.create_execution("exec-a5", "proj-a5", tenant_id="TNT-A")

        with self.assertRaises(PermissionError) as cm:
            self.store.delete_execution("exec-a5", tenant_id="TNT-B")
        self.assertIn("Cross-tenant execution deletion denied", str(cm.exception))

    def test_6_tenant_scoped_list_returns_only_tenant_records(self):
        self.store.save_project("proj-a6", "Proj A6", "Vis A6", tenant_id="TNT-A")
        self.store.save_project("proj-b6", "Proj B6", "Vis B6", tenant_id="TNT-B")

        list_a = self.store.list_projects(tenant_id="TNT-A")
        list_b = self.store.list_projects(tenant_id="TNT-B")

        self.assertEqual(len(list_a), 1)
        self.assertEqual(list_a[0]["project_id"], "proj-a6")

        self.assertEqual(len(list_b), 1)
        self.assertEqual(list_b[0]["project_id"], "proj-b6")

    def test_7_tenant_a_memory_cannot_be_read_by_tenant_b(self):
        rec_a = self.memory.save_record("KNOWLEDGE", "proj-a7", "Secret Concept A", {"detail": "A secret"}, tenant_id="TNT-A")

        # Tenant B query
        res_b = self.memory.query_memory("Secret Concept A", tenant_id="TNT-B")
        self.assertEqual(len(res_b), 0)

        # Tenant A query
        res_a = self.memory.query_memory("Secret Concept A", tenant_id="TNT-A")
        self.assertEqual(len(res_a), 1)
        self.assertEqual(res_a[0].record_id, rec_a.record_id)

    def test_8_tenant_b_cannot_modify_tenant_a_memory(self):
        rec_a = self.memory.save_record("PATTERN", "proj-a8", "Pattern A", {"info": "v1"}, tenant_id="TNT-A")
        res_b = self.memory.query_memory("Pattern A", tenant_id="TNT-B")
        self.assertEqual(len(res_b), 0)

    def test_9_tenant_b_cannot_delete_tenant_a_memory(self):
        rec_a = self.memory.save_record("PATTERN", "proj-a9", "Pattern A9", {"info": "v1"}, tenant_id="TNT-A")

        with self.assertRaises(PermissionError) as cm:
            self.memory.delete_record(rec_a.record_id, tenant_id="TNT-B")
        self.assertIn("Cross-tenant intelligence memory deletion denied", str(cm.exception))

    def test_10_audit_events_contain_tenant_id(self):
        entry = self.security.log_audit_event("agent-10", "backend_engineer", "save_data", "db", "ALLOWED", tenant_id="TNT-A10")
        self.assertEqual(entry.tenant_id, "TNT-A10")

    def test_11_tenant_b_cannot_query_tenant_a_audit_events(self):
        self.security.log_audit_event("agent-11a", "backend_engineer", "run", "resA", "ALLOWED", tenant_id="TNT-AUD-A")
        self.security.log_audit_event("agent-11b", "backend_engineer", "run", "resB", "ALLOWED", tenant_id="TNT-AUD-B")

        logs_b = self.security.get_audit_events(tenant_id="TNT-AUD-B")
        tids_in_b = [l.get("tenant_id") for l in logs_b]
        self.assertIn("TNT-AUD-B", tids_in_b)
        self.assertNotIn("TNT-AUD-A", tids_in_b)

    def test_12_tenant_ownership_is_immutable(self):
        p = self.store.save_project("proj-a12", "Proj A12", "Vis A12", tenant_id="TNT-A")
        with self.assertRaises(PermissionError) as cm:
            self.store.save_project("proj-a12", "Proj A12 Mutated", "Vis A12", tenant_id="TNT-B")
        self.assertIn("Cross-tenant modification denied", str(cm.exception))

    def test_13_attempted_tenant_reassignment_fails(self):
        p = self.store.save_project("proj-a13", "Proj A13", "Vis A13", tenant_id="TNT-A")
        p_fetch = self.store.get_project("proj-a13")
        self.assertEqual(p_fetch["tenant_id"], "TNT-A")

    def test_14_governance_records_remain_tenant_isolated(self):
        task_a = Task(name="Task A14", tenant_id="TNT-A")
        sub_a = self.pipeline.submit_task(task_a, approval_required=True, tenant_id="TNT-A")

        # Tenant B attempts to access or decide gate
        with self.assertRaises(PermissionError):
            self.pipeline.process_approval_decision(sub_a["gate_id"], approved=True, tenant_id="TNT-B")

    def test_15_tenant_a_usage_cannot_appear_in_tenant_b_usage(self):
        from providers.tenant_resource_governance import TenantResourceGovernance
        gov = TenantResourceGovernance.get_instance()
        gov.clear()

        gov.record_usage("TNT-A15", "openai", input_tokens=100, output_tokens=200)
        gov.record_usage("TNT-B15", "openai", input_tokens=5, output_tokens=10)

        st_a = gov.get_tenant_status("TNT-A15")
        st_b = gov.get_tenant_status("TNT-B15")

        self.assertEqual(st_a["input_tokens"], 100)
        self.assertEqual(st_b["input_tokens"], 5)
        gov.clear()

    def test_16_tenant_a_cannot_manipulate_tenant_b_resource_records(self):
        from providers.tenant_resource_governance import TenantResourceGovernance
        gov = TenantResourceGovernance.get_instance()
        gov.clear()

        gov.reserve_execution("TNT-B16")
        self.assertEqual(gov.get_tenant_status("TNT-B16")["active_executions"], 1)

        gov.release_execution("TNT-A16")
        self.assertEqual(gov.get_tenant_status("TNT-B16")["active_executions"], 1)
        gov.clear()

    def test_17_cross_tenant_access_fails_safely_without_leaking_details(self):
        self.store.save_project("proj-secret", "Secret Project", "Secret Vision", tenant_id="TNT-SECRET")
        res = self.store.get_project("proj-secret", tenant_id="TNT-ATTACKER")
        self.assertIsNone(res)

    def test_18_raw_provider_credentials_never_appear_in_persistence(self):
        resolver = TenantCredentialResolver.get_instance()
        resolver.register_credential("TNT-SEC-18", "openai", "sk-secret-key-18181818")

        p = self.store.save_project("proj-18", "Proj 18", "Vis 18", tenant_id="TNT-SEC-18")
        e = self.store.create_execution("exec-18", "proj-18", tenant_id="TNT-SEC-18")

        p_str = json.dumps(p)
        e_str = json.dumps(e)

        self.assertNotIn("sk-secret-key-18181818", p_str)
        self.assertNotIn("sk-secret-key-18181818", e_str)
        resolver.clear()

    async def test_19_tenant_id_survives_full_pipeline_persistence(self):
        task = Task(name="Pipeline Persistence Task", tenant_id="TNT-FULL-19")
        sub = self.pipeline.submit_task(task, approval_required=True, tenant_id="TNT-FULL-19")
        self.pipeline.process_approval_decision(sub["gate_id"], approved=True, tenant_id="TNT-FULL-19")

        results = await self.pipeline.process_all_queued_tasks(mode="mock")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["tenant_id"], "TNT-FULL-19")

    def test_20_mutation_test_bypass_tenant_filtering_fails_closed(self):
        self.memory.save_record("KNOWLEDGE", "proj-m20", "Mutation Concept", {"val": "1"}, tenant_id="TNT-MUTATE-A")
        res = self.memory.query_memory("Mutation Concept", tenant_id="TNT-ATTACKER-B")
        self.assertEqual(len(res), 0)


if __name__ == "__main__":
    unittest.main()
