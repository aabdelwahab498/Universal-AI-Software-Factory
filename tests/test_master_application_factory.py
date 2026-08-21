"""
Master Application Factory Integration Test Suite (v1.0.0)
Phase 4.7 — Verification Test Suite
"""

from __future__ import annotations
import ast
import json
import os
import shutil
import tempfile
import unittest
from typing import Dict, Any

import mobile_factory.code_generation.models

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
from orchestration.master_factory import MasterApplicationFactory
from orchestration.execution_plan import StepStatus
from orchestration.execution_result import ExecutionState
from orchestration.errors import ValidationError, SecurityViolationError
from commands.generate_app import execute_generate_app


class TestMasterApplicationFactory(unittest.TestCase):
    """Integration & Golden Master test suite for MasterApplicationFactory."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _create_golden_spec(self) -> FullStackProjectSpecification:
        return FullStackProjectSpecification(
            project_name="GoldenMasterApp",
            description="Golden Master E2E Integration Project",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="Customer",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("name", "string", is_required=True),
                            DomainEntityField("email", "string", is_required=True),
                        ],
                    ),
                    DomainEntity(
                        entity_name="Order",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("total_amount", "decimal", is_required=True),
                        ],
                    ),
                ]
            ),
            clients=[
                ClientSpecification(
                    platform="web",
                    framework="react",
                    language="typescript",
                    api_client_strategy="axios",
                    state_management="zustand",
                ),
                ClientSpecification(
                    platform="mobile",
                    framework="flutter",
                    language="dart",
                    api_client_strategy="dio",
                    state_management="provider",
                ),
            ],
            backend=BackendSpecification(
                language="python",
                framework="fastapi",
                runtime_version="python3.11",
            ),
            database=DatabaseSpecification(
                engine="postgresql",
                migration_strategy="alembic",
            ),
            auth=AuthSpecification(enabled=True, type="jwt"),
        )

    def test_golden_master_integration_e2e(self):
        """
        Golden Master E2E Test:
        FullStackProjectSpecification -> MasterApplicationFactory -> FullStackOrchestrator
        -> client artifacts -> backend artifacts -> database artifacts -> verification
        -> deterministic manifest -> successful atomic commit.
        """
        spec = self._create_golden_spec()
        factory = MasterApplicationFactory()
        result = factory.generate_application(spec, output_dir=self.temp_dir)

        self.assertEqual(result.state, ExecutionState.SUCCESS)
        self.assertEqual(len(result.errors), 0)
        self.assertIn("react_client", result.verified_targets)
        self.assertIn("flutter_client", result.verified_targets)
        self.assertIn("python_backend", result.verified_targets)
        self.assertIn("database_scripts", result.verified_targets)
        self.assertIn("static_code_verification", result.verified_targets)
        self.assertGreater(result.artifact_manifest["artifact_count"], 0)
        self.assertGreater(len(result.written_files), 0)

        # Verify disk output files committed cleanly
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "app", "main.py")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "src", "App.tsx")))
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, "lib", "main.dart")))

    def test_generate_from_json(self):
        """Test generating application directly from specification JSON string."""
        spec = self._create_golden_spec()
        json_str = spec.to_json()

        factory = MasterApplicationFactory()
        result = factory.generate_from_json(json_str, output_dir=self.temp_dir)

        self.assertEqual(result.state, ExecutionState.SUCCESS)
        self.assertEqual(result.project_name, "GoldenMasterApp")

    def test_generate_from_file(self):
        """Test generating application directly from a specification JSON file path."""
        spec = self._create_golden_spec()
        spec_path = os.path.join(self.temp_dir, "project_spec.json")
        out_target = os.path.join(self.temp_dir, "out")

        with open(spec_path, "w", encoding="utf-8") as f:
            f.write(spec.to_json())

        factory = MasterApplicationFactory()
        result = factory.generate_from_file(spec_path, output_dir=out_target)

        self.assertEqual(result.state, ExecutionState.SUCCESS)
        self.assertTrue(os.path.exists(os.path.join(out_target, "app", "main.py")))

    def test_cli_generate_app_command(self):
        """Test factory-cli generate-app subcommand execution."""
        spec = self._create_golden_spec()
        spec_path = os.path.join(self.temp_dir, "cli_spec.json")
        out_target = os.path.join(self.temp_dir, "cli_out")

        with open(spec_path, "w", encoding="utf-8") as f:
            f.write(spec.to_json())

        exit_code = execute_generate_app(spec_path, output_dir=out_target)
        self.assertEqual(exit_code, 0)
        self.assertTrue(os.path.exists(os.path.join(out_target, "app", "main.py")))

    def test_invalid_json_handling(self):
        """Test handling of invalid JSON string input."""
        factory = MasterApplicationFactory()
        with self.assertRaises(ValidationError):
            factory.generate_from_json("{invalid json")

    def test_missing_file_handling(self):
        """Test handling of non-existent specification file path."""
        factory = MasterApplicationFactory()
        with self.assertRaises(ValidationError):
            factory.generate_from_file("non_existent_file_path_12345.json")

    def test_failure_path_rollback_and_skipped_steps(self):
        """Test failure in intermediate factory halts execution, skips downstream steps, and rolls back disk files."""
        spec = FullStackProjectSpecification(
            project_name="FailureApp",
            domain=DomainSpecification(entities=[]),  # Empty entities causes contract error
        )
        factory = MasterApplicationFactory()
        out_target = os.path.join(self.temp_dir, "fail_out")
        result = factory.generate_application(spec, output_dir=out_target)

        self.assertIn(result.state, {ExecutionState.FAILED, ExecutionState.ROLLED_BACK})
        self.assertGreater(len(result.errors), 0)

        # Verify downstream steps SKIPPED
        skipped_steps = [s for s in result.plan.steps if s.status == StepStatus.SKIPPED]
        self.assertGreater(len(skipped_steps), 0)

        # Verify output directory is clean (rollback)
        if os.path.exists(out_target):
            self.assertEqual(len(os.listdir(out_target)), 0)

    def test_determinism(self):
        """Test that identical specs produce identical execution plans and manifests."""
        spec = self._create_golden_spec()
        factory = MasterApplicationFactory()

        plan1 = factory.create_execution_plan(spec)
        plan2 = factory.create_execution_plan(spec)
        self.assertEqual(plan1.to_dict(), plan2.to_dict())

        res1 = factory.generate_application(spec)
        res2 = factory.generate_application(spec)
        self.assertEqual(res1.artifact_manifest, res2.artifact_manifest)

    def test_ast_master_factory_boundary(self):
        """AST audit: prove factories do NOT import MasterApplicationFactory or orchestration."""
        factories = [
            "factory_backend/backend_generator.py",
            "factory_python/python_generator.py",
            "factory_database/database_generator.py",
            "factory_frontend/react_generator.py",
            "factory_mobile/flutter_generator.py",
        ]

        forbidden = ["MasterApplicationFactory", "orchestration", "full_stack_orchestrator"]

        for fpath in factories:
            if not os.path.exists(fpath):
                continue
            with open(fpath, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read())

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        for forb in forbidden:
                            self.assertNotIn(
                                forb, alias.name, f"Forbidden import '{alias.name}' found in {fpath}"
                            )
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        for forb in forbidden:
                            self.assertNotIn(
                                forb, node.module, f"Forbidden importFrom '{node.module}' found in {fpath}"
                            )


if __name__ == "__main__":
    unittest.main()
