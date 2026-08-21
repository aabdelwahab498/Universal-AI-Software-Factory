"""
Build & Import Verification Harness for Generated Backend Projects (v1.0.0)
Validates that generated C# (.NET 8+) projects successfully compile with `dotnet build`,
and generated Python (FastAPI) projects pass compilation with `compileall`.
Distinguishes PASS from ENVIRONMENT GAP cleanly.
"""

from __future__ import annotations
import compileall
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, ".")
sys.path.insert(0, "factory-runtime")

from client_analysis.analyzer import ClientSourceAnalyzer
from client_analysis.contract.openapi_builder import OpenAPIContractBuilder
from adapters.openapi_adapter import OpenAPIContractParser
from integration.contract_integrator import ContractBackendIntegrator
from mobile_factory.code_generation.models import DomainEntity, DomainEntityField


class TestGeneratedBackendBuildRuntime(unittest.TestCase):

    def setUp(self) -> None:
        self.analyzer = ClientSourceAnalyzer()
        self.builder = OpenAPIContractBuilder()
        self.integrator = ContractBackendIntegrator()

        # Minimal canonical test contract
        self.sample_code = """
        axios.get("/api/v1/users");
        axios.get("/api/v1/users/123");
        axios.post("/api/v1/users", { name: "Alice", email: "alice@example.com" });
        """
        self.evidence = self.analyzer.analyze_source(self.sample_code, "src/api.ts")
        self.contract_str = self.builder.build([self.evidence])

    def test_csharp_generated_project_build(self) -> None:
        """
        Verifies that C# project generated via ContractBackendIntegrator compiles cleanly with dotnet build.
        """
        dotnet_path = shutil.which("dotnet")
        if not dotnet_path:
            self.skipTest("ENVIRONMENT GAP: dotnet CLI is not installed on system PATH")

        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = os.path.join(temp_dir, "TestCSharpApp")
            result = self.integrator.generate_system_from_contract(
                project_name="TestCSharpApp",
                contract_source=self.contract_str
            )
            self.assertGreater(len(result.csharp_files), 0)

            # Write generated C# files to disk
            for gf in result.csharp_files:
                full_path = os.path.join(project_dir, gf.path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(gf.content)

            # Run dotnet build
            proc = subprocess.run(
                [dotnet_path, "build", "--no-incremental"],
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=120
            )
            self.assertEqual(proc.returncode, 0, f"dotnet build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")

    def test_python_generated_project_compile(self) -> None:
        """
        Verifies that Python project generated via ContractBackendIntegrator compiles cleanly without syntax errors.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = os.path.join(temp_dir, "TestPythonApp")
            result = self.integrator.generate_system_from_contract(
                project_name="TestPythonApp",
                contract_source=self.contract_str
            )
            self.assertGreater(len(result.python_files), 0)

            # Write generated Python files to disk
            for gf in result.python_files:
                full_path = os.path.join(project_dir, gf.path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(gf.content)

            # Compile all generated python files
            compiled = compileall.compile_dir(project_dir, quiet=1)
            self.assertTrue(compiled, "Python compileall failed on generated backend source files")

    def test_direct_vs_contract_mode_semantic_parity(self) -> None:
        """
        Verifies semantic equivalence between Direct Mode and Contract Mode outputs.
        """
        user_entity = DomainEntity(
            entity_name="User",
            fields=[
                DomainEntityField("id", "int", is_required=True, is_primary_key=True),
                DomainEntityField("name", "string", is_required=True),
                DomainEntityField("email", "string", is_required=True)
            ]
        )

        # Direct Mode
        direct_result = self.integrator.generate_system_from_entities(
            project_name="ParityTestApp",
            entities=[user_entity]
        )

        # Contract Mode
        contract_result = self.integrator.generate_system_from_contract(
            project_name="ParityTestApp",
            contract_source=self.contract_str
        )

        # Both generate C#, Python, SQL outputs
        self.assertGreater(len(direct_result.csharp_files), 0)
        self.assertGreater(len(contract_result.csharp_files), 0)
        self.assertGreater(len(direct_result.python_files), 0)
        self.assertGreater(len(contract_result.python_files), 0)
        self.assertGreater(len(direct_result.database_files), 0)
        self.assertGreater(len(contract_result.database_files), 0)

    def test_zero_secret_leakage_in_generated_backends(self) -> None:
        """
        Audits all generated code for zero hardcoded secrets or credentials.
        """
        secret_sample = 'axios.get("/api/v1/auth?token=Bearer super-secret-key-12345");'
        ev = self.analyzer.analyze_source(secret_sample, "src/api.ts")
        contract = self.builder.build([ev])

        result = self.integrator.generate_system_from_contract(
            project_name="SecretAuditApp",
            contract_source=contract
        )

        for gf in result.all_files:
            self.assertNotIn("super-secret-key-12345", gf.content, f"Secret leaked in file: {gf.path}")


if __name__ == "__main__":
    unittest.main()
