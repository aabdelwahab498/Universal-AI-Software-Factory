# tests/test_factory_intelligence.py
"""Comprehensive Test Suite for Universal AI Software Factory v0.20.5 - Persistent Intelligence Engine."""

import sys
import os
import unittest
import tempfile
from pathlib import Path

# Add factory-runtime and workspace root to sys.path
workspace_dir = Path(__file__).resolve().parent.parent
runtime_dir = workspace_dir / "factory-runtime"

if str(runtime_dir) not in sys.path:
    sys.path.insert(0, str(runtime_dir))
if str(workspace_dir) not in sys.path:
    sys.path.insert(0, str(workspace_dir))

from intelligence.persistent_memory import PersistentIntelligenceMemory
from intelligence.context_retrieval import KnowledgeContextEngine
from intelligence.decision_memory import DecisionMemoryManager
from intelligence.knowledge_graph import ProjectKnowledgeGraph
from intelligence.agent_feedback import AgentSelfImprovementLoop


class TestFactoryIntelligence(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test_intelligence.db")
        self.memory = PersistentIntelligenceMemory(db_path=self.db_path)

    def tearDown(self):
        try:
            self.tmp_dir.cleanup()
        except Exception:
            pass

    def test_persistent_intelligence_memory(self):
        rec = self.memory.save_record(
            category="PATTERN",
            project_id="proj-test",
            key_concept="Redis Caching Layer",
            content={"ttl": 3600, "policy": "LRU"},
            tags=["redis", "caching"]
        )
        self.assertIsNotNone(rec.record_id)
        self.assertEqual(rec.key_concept, "Redis Caching Layer")

        results = self.memory.query_memory("caching")
        self.assertGreater(len(results), 0)

    def test_knowledge_context_engine(self):
        engine = KnowledgeContextEngine(memory=self.memory)
        ctx = engine.assemble_context(
            agent_name="ArchitectAgent",
            raw_prompt="Design a clean microservices architecture for FastAPI backend.",
            project_id="proj-test"
        )
        self.assertIn("ArchitectAgent", ctx.assembled_prompt)
        self.assertGreater(len(ctx.assembled_prompt), 50)

    def test_decision_memory_manager(self):
        dmm = DecisionMemoryManager(memory=self.memory)
        adr = dmm.record_decision(
            project_id="proj-test",
            decision_name="PostgreSQL Database Selection",
            reason="High scalability and JSONB support required",
            alternative_options=["MongoDB", "MySQL"],
            chosen_solution="PostgreSQL",
            confidence_score=0.92,
            impact="HIGH"
        )
        self.assertEqual(adr.chosen_solution, "PostgreSQL")
        self.assertEqual(adr.confidence_score, 0.92)

        decisions = dmm.get_decisions_for_project("proj-test")
        self.assertEqual(len(decisions), 1)

    def test_project_knowledge_graph(self):
        pkg = ProjectKnowledgeGraph()
        pkg.build_project_topology("proj-1", "Mishkat AI")
        summary = pkg.get_graph_summary()

        self.assertGreater(summary["total_nodes"], 3)
        self.assertGreater(summary["total_edges"], 2)

        related = pkg.get_related_nodes("proj-1")
        self.assertGreater(len(related), 0)

    def test_agent_self_improvement_loop(self):
        loop = AgentSelfImprovementLoop(memory=self.memory)
        eval_res = loop.evaluate_execution_run(
            execution_id="exec-101",
            project_id="proj-test",
            agent_name="ArchitectAgent",
            success=True,
            duration=1.2,
            cost_usd=0.002
        )
        self.assertTrue(eval_res.success)
        self.assertEqual(eval_res.quality_score, 95.0)
        self.assertGreater(len(eval_res.what_worked), 0)

        # Failure evaluation test
        fail_res = loop.evaluate_execution_run(
            execution_id="exec-102",
            project_id="proj-test",
            agent_name="BackendAgent",
            success=False,
            duration=0.5,
            cost_usd=0.001,
            error_message="SyntaxError on line 12"
        )
        self.assertFalse(fail_res.success)
        self.assertEqual(fail_res.quality_score, 40.0)


if __name__ == "__main__":
    unittest.main()
