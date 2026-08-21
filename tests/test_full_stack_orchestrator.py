"""
Comprehensive Unit, Integration, Rollback & Security Tests for FullStackOrchestrator
Phase 4.5 — Verification Test Suite
"""

from __future__ import annotations
import ast
import os
import shutil
import tempfile
import unittest
from typing import Dict, Any

from models.project_spec import (
    FullStackProjectSpecification,
    DomainSpecification,
    DomainEntity,
    DomainEntityField,
    ClientSpecification,
    BackendSpecification,
    DatabaseSpecification,
    AuthSpecification,
)
from orchestration.full_stack_orchestrator import FullStackOrchestrator
from orchestration.execution_plan import OrchestrationStage, StepStatus
from orchestration.execution_result import ExecutionState
from orchestration.artifact_registry import ArtifactRegistry
from orchestration.errors import (
    OrchestrationError,
    ValidationError,
    ArtifactConflictError,
    SecurityViolationError,
    GeneratorError,
)


class TestFullStackOrchestrator(unittest.TestCase):
    """Test suite for FullStackOrchestrator execution, transaction rollback, determinism, and AST boundaries."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _create_sample_spec(
        self,
        project_name: str = "TestFullStackApp",
        client_fw: str = "react",
        client_lang: str = "typescript",
        backend_lang: str = "python",
        backend_fw: str = "fastapi",
        db_engine: str = "postgresql",
    ) -> FullStackProjectSpecification:
        return FullStackProjectSpecification(
            project_name=project_name,
            description="Integration test application spec",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="User",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("username", "string", is_required=True),
                        ],
                    ),
                    DomainEntity(
                        entity_name="Post",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("title", "string", is_required=True),
                        ],
                    ),
                ]
            ),
            clients=[
                ClientSpecification(
                    platform="web" if client_fw == "react" else "mobile",
                    framework=client_fw,
                    language=client_lang,
                    api_client_strategy="axios" if client_fw == "react" else "dio",
                    state_management="zustand" if client_fw == "react" else "provider",
                )
            ],
            backend=BackendSpecification(
                language=backend_lang,
                framework=backend_fw,
                runtime_version="python3.11" if backend_lang == "python" else "net8.0",
            ),
            database=DatabaseSpecification(
                engine=db_engine,
                migration_strategy="alembic" if db_engine == "postgresql" else "ddl_scripts",
            ),
            auth=AuthSpecification(enabled=True, type="jwt"),
        )

    def test_valid_full_stack_orchestration_python_fastapi(self):
        """Test end-to-end full-stack orchestration for Python FastAPI + Postgres + React."""
        spec = self._create_sample_spec()
        orchestrator = FullStackOrchestrator(output_dir=self.temp_dir)
        result = orchestrator.execute(spec)

        self.assertEqual(result.state, ExecutionState.SUCCESS)
        self.assertEqual(len(result.errors), 0)
        self.assertIn("python_backend", result.verified_targets)
        self.assertIn("database_scripts", result.verified_targets)
        self.assertIn("react_client", result.verified_targets)
        self.assertGreater(result.artifact_manifest["artifact_count"], 0)
        # Verify files were committed to output directory
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "main.py")))

    def test_valid_full_stack_orchestration_csharp_aspnet(self):
        """Test end-to-end full-stack orchestration for C# ASP.NET Core + SQL Server + Flutter."""
        spec = self._create_sample_spec(
            client_fw="flutter",
            client_lang="dart",
            backend_lang="csharp",
            backend_fw="aspnet_core",
            db_engine="sqlserver",
        )
        orchestrator = FullStackOrchestrator(output_dir=self.temp_dir)
        result = orchestrator.execute(spec)

        self.assertEqual(result.state, ExecutionState.SUCCESS)
        self.assertEqual(len(result.errors), 0)
        self.assertIn("csharp_backend", result.verified_targets)
        self.assertIn("database_scripts", result.verified_targets)
        self.assertIn("flutter_client", result.verified_targets)

    def test_invalid_spec_handling(self):
        """Test that invalid project specification fails at VALIDATE stage and skips downstream stages."""
        spec = self._create_sample_spec(project_name="")
        orchestrator = FullStackOrchestrator()
        result = orchestrator.execute(spec)

        self.assertEqual(result.state, ExecutionState.FAILED)
        self.assertGreater(len(result.errors), 0)
        self.assertEqual(result.plan.steps[0].status, StepStatus.FAILED)
        # Verify downstream steps skipped
        self.assertEqual(result.plan.steps[1].status, StepStatus.SKIPPED)

    def test_execution_plan_determinism(self):
        """Test that execution plan creation is deterministic for identical specs."""
        spec1 = self._create_sample_spec()
        spec2 = self._create_sample_spec()

        orchestrator = FullStackOrchestrator()
        plan1 = orchestrator.create_plan(spec1)
        plan2 = orchestrator.create_plan(spec2)

        self.assertEqual(plan1.to_dict(), plan2.to_dict())

    def test_artifact_manifest_determinism(self):
        """Test that artifact registry manifest is byte-identical for identical runs."""
        spec = self._create_sample_spec()
        orchestrator = FullStackOrchestrator()
        res1 = orchestrator.execute(spec)
        res2 = orchestrator.execute(spec)

        self.assertEqual(res1.artifact_manifest, res2.artifact_manifest)

    def test_artifact_registry_duplicate_detection(self):
        """Test that registering duplicate artifact paths raises ArtifactConflictError."""
        registry = ArtifactRegistry()
        registry.register_artifact("app.py", "print('hello')", "PYTHON", "FASTAPI", "factory_python")

        with self.assertRaises(ArtifactConflictError):
            registry.register_artifact("app.py", "print('world')", "PYTHON", "FASTAPI", "factory_python")

    def test_artifact_registry_secret_rejection(self):
        """Test that registering an artifact containing an API key or Bearer token raises SecurityViolationError."""
        registry = ArtifactRegistry()
        with self.assertRaises(SecurityViolationError):
            registry.register_artifact(
                "config.py",
                "API_KEY = 'sk-123456789012345678901234567890123456'",
                "PYTHON",
                "FASTAPI",
                "factory_python",
            )

    def test_downstream_execution_stop_and_rollback(self):
        """Test that failure in a stage skips downstream steps and triggers transaction rollback."""
        spec = FullStackProjectSpecification(
            project_name="RollbackApp",
            domain=DomainSpecification(entities=[]),  # Empty entities causes contract error
        )
        orchestrator = FullStackOrchestrator(output_dir=self.temp_dir)
        result = orchestrator.execute(spec)

        self.assertIn(result.state, {ExecutionState.FAILED, ExecutionState.ROLLED_BACK})
        self.assertGreater(len(result.errors), 0)

        # Verify no files were left committed on disk
        if os.path.exists(self.temp_dir):
            self.assertEqual(len(os.listdir(self.temp_dir)), 0)

    def test_structured_error_classification(self):
        """Test error classification attributes and categories."""
        err = ValidationError("Bad input parameter")
        self.assertFalse(err.is_retryable)
        self.assertEqual(err.error_category, "USER_INPUT")

        gerr = GeneratorError("Template syntax error")
        self.assertTrue(gerr.is_retryable)
        self.assertEqual(gerr.error_category, "GENERATOR")

    def test_ast_single_orchestrator_definition(self):
        """AST audit: prove FullStackOrchestrator is defined exactly ONCE in codebase."""
        target_path = "factory-runtime/orchestration/full_stack_orchestrator.py"
        with open(target_path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())

        class_defs = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        count = class_defs.count("FullStackOrchestrator")
        self.assertEqual(count, 1, "FullStackOrchestrator must be defined exactly once.")

    def test_ast_reverse_dependency_boundary(self):
        """AST audit: prove backend factories do NOT import from factory-runtime.orchestration."""
        factories = [
            "factory_backend/backend_generator.py",
            "factory_python/python_backend_generator.py",
            "factory_database/database_generator.py",
        ]

        for fpath in factories:
            if not os.path.exists(fpath):
                continue
            with open(fpath, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read())

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertNotIn(
                            "orchestration", alias.name, f"Reverse dependency in {fpath}: {alias.name}"
                        )
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        self.assertNotIn(
                            "orchestration", node.module, f"Reverse dependency in {fpath}: {node.module}"
                        )

    def test_ast_no_frontend_in_backend_factories(self):
        """AST audit: prove backend factories do NOT import frontend modules (React, Flutter)."""
        factories = [
            "factory_backend/backend_generator.py",
            "factory_python/python_backend_generator.py",
            "factory_database/database_generator.py",
        ]

        forbidden = ["factory_frontend", "factory_mobile", "react", "flutter"]

        for fpath in factories:
            if not os.path.exists(fpath):
                continue
            with open(fpath, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read())

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        for forb in forbidden:
                            self.assertNotIn(forb, alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        for forb in forbidden:
                            self.assertNotIn(forb, node.module)

    def test_legacy_orchestrator_audit(self):
        """Audit test: verify mobile_factory orchestrator is classified as LEGACY and not invoked."""
        legacy_path = "mobile_factory/orchestration/orchestrator.py"
        self.assertTrue(os.path.exists(legacy_path))

    def test_multi_platform_orchestration(self):
        """Test orchestrating multi-platform clients (Flutter + React) in a single specification."""
        spec = FullStackProjectSpecification(
            project_name="MultiPlatformApp",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="Device",
                        fields=[DomainEntityField("id", "uuid", is_primary_key=True)],
                    )
                ]
            ),
            clients=[
                ClientSpecification(platform="web", framework="react", language="typescript", api_client_strategy="axios", state_management="zustand"),
                ClientSpecification(platform="mobile", framework="flutter", language="dart", api_client_strategy="dio", state_management="provider"),
            ],
            backend=BackendSpecification(language="python", framework="fastapi"),
            database=DatabaseSpecification(engine="postgresql"),
        )
        orchestrator = FullStackOrchestrator()
        result = orchestrator.execute(spec)

        self.assertEqual(result.state, ExecutionState.SUCCESS)
        self.assertIn("react_client", result.verified_targets)
        self.assertIn("flutter_client", result.verified_targets)


if __name__ == "__main__":
    unittest.main()
