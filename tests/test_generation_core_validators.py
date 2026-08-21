"""
Tests for Real Core Quality Validators (v0.19.1 Step 2).
Validates GenerationValidator, ArchitectureValidator, SecurityValidator,
DependencyValidator, and QualityPipelineValidator integration, ensuring
positive and negative tests enforce zero fake passes and truthful diagnostic output.
"""

import unittest
import sys
from pathlib import Path

workspace_dir = Path(__file__).resolve().parent.parent
gen_dir = workspace_dir / "factory-generation"
runtime_dir = workspace_dir / "factory-runtime"

for p in [str(gen_dir), str(workspace_dir), str(runtime_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from factory_generation.generation_quality.quality_contract import (
        DiagnosticSeverity,
        QualityStatus,
        QualityDiagnostic,
        QualityAuditResult,
    )
    from factory_generation.generation_quality.generation_validator import GenerationValidator
    from factory_generation.generation_quality.architecture_validator import ArchitectureValidator
    from factory_generation.generation_quality.security_validator import SecurityValidator
    from factory_generation.generation_quality.dependency_validator import DependencyValidator
    from factory_generation.generation_quality.quality_validator import QualityPipelineValidator
    from factory_generation.generation_core.generation_context import GenerationContext
except ImportError:
    from generation_quality.quality_contract import (
        DiagnosticSeverity,
        QualityStatus,
        QualityDiagnostic,
        QualityAuditResult,
    )
    from generation_quality.generation_validator import GenerationValidator
    from generation_quality.architecture_validator import ArchitectureValidator
    from generation_quality.security_validator import SecurityValidator
    from generation_quality.dependency_validator import DependencyValidator
    from generation_quality.quality_validator import QualityPipelineValidator
    from generation_core.generation_context import GenerationContext


class TestGenerationCoreValidators(unittest.TestCase):

    def setUp(self):
        self.gen_val = GenerationValidator()
        self.arch_val = ArchitectureValidator()
        self.sec_val = SecurityValidator()
        self.dep_val = DependencyValidator()
        self.pipeline_val = QualityPipelineValidator(
            generation_validator=self.gen_val,
            architecture_validator=self.arch_val,
            security_validator=self.sec_val,
            dependency_validator=self.dep_val
        )

    # ------------------------------------------------------------------
    # 1. GenerationValidator Tests (Positive & Negative)
    # ------------------------------------------------------------------
    def test_generation_validator_valid_manifest(self):
        manifest = {
            "README.md": "# Title\nDocumentation",
            "src/main.py": "print('hello')",
            "tests/test_main.py": "def test_foo(): assert True"
        }
        res = self.gen_val.validate(manifest)
        self.assertTrue(res.accepted)
        self.assertEqual(res.status, QualityStatus.PASS)

    def test_generation_validator_empty_manifest_rejection(self):
        res = self.gen_val.validate({})
        self.assertFalse(res.accepted)
        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertTrue(any(d.rule_id == "GEN-EMPTY-MANIFEST" for d in res.diagnostics))

    def test_generation_validator_empty_file_rejection(self):
        manifest = {
            "README.md": "# Docs",
            "src/empty.py": "   \n  \t  ",
            "tests/test_foo.py": "def test(): pass"
        }
        res = self.gen_val.validate(manifest)
        self.assertFalse(res.accepted)
        self.assertTrue(any(d.rule_id == "GEN-EMPTY-FILE" for d in res.diagnostics))

    def test_generation_validator_invalid_path_rejection(self):
        manifest = {
            "README.md": "# Docs",
            "src\\invalid\\path.py": "print(1)",
            "tests/test_foo.py": "def test(): pass"
        }
        res = self.gen_val.validate(manifest)
        self.assertFalse(res.accepted)
        self.assertTrue(any(d.rule_id == "GEN-INVALID-PATH" for d in res.diagnostics))

    def test_generation_validator_duplicate_case_path_rejection(self):
        manifest = {
            "README.md": "# Docs",
            "src/main.py": "print('main')",
            "src/MAIN.py": "print('MAIN')",
            "tests/test_foo.py": "def test(): pass"
        }
        res = self.gen_val.validate(manifest)
        self.assertFalse(res.accepted)
        self.assertTrue(any(d.rule_id == "GEN-DUPLICATE-PATH" for d in res.diagnostics))

    # ------------------------------------------------------------------
    # 2. ArchitectureValidator Tests (Positive & Negative)
    # ------------------------------------------------------------------
    def test_architecture_validator_clean_architecture_pass(self):
        manifest = {
            "domain/models.py": "class User:\n    pass\n",
            "infrastructure/db.py": "from domain.models import User\nclass Repo:\n    pass\n"
        }
        res = self.arch_val.validate(manifest)
        self.assertTrue(res.accepted)
        self.assertEqual(res.status, QualityStatus.PASS)

    def test_architecture_validator_illegal_layer_coupling_rejection(self):
        manifest = {
            "domain/user.py": "import infrastructure.db\nclass User:\n    pass\n"
        }
        res = self.arch_val.validate(manifest)
        self.assertFalse(res.accepted)
        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertTrue(any(d.rule_id == "ARCH-ILLEGAL-LAYER-COUPLING" for d in res.diagnostics))

    def test_architecture_validator_db_logic_in_domain_rejection(self):
        manifest = {
            "domain/models/order.py": "class Order:\n    def save(self):\n        query = 'SELECT * FROM orders'\n"
        }
        res = self.arch_val.validate(manifest)
        self.assertFalse(res.accepted)
        self.assertTrue(any(d.rule_id == "ARCH-DB-LOGIC-IN-DOMAIN" for d in res.diagnostics))

    # ------------------------------------------------------------------
    # 3. SecurityValidator Tests (Positive & Negative)
    # ------------------------------------------------------------------
    def test_security_validator_clean_code_pass(self):
        manifest = {
            "app.py": "def calculate(a, b):\n    return a + b\n"
        }
        res = self.sec_val.validate(manifest)
        self.assertTrue(res.accepted)
        self.assertEqual(res.status, QualityStatus.PASS)

    def test_security_validator_eval_exec_rejection(self):
        manifest = {
            "calculator.py": "def run_user_input(code):\n    return eval(code)\n"
        }
        res = self.sec_val.validate(manifest)
        self.assertFalse(res.accepted)
        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertTrue(any(d.rule_id == "SEC-DANGEROUS-EXEC" for d in res.diagnostics))

    def test_security_validator_hardcoded_secret_rejection(self):
        manifest = {
            "config.py": "AWS_SECRET_ACCESS_KEY = 'AKIAIOSFODNN7EXAMPLE/EXTRASECRET'\n"
        }
        res = self.sec_val.validate(manifest)
        self.assertFalse(res.accepted)
        self.assertTrue(any(d.rule_id == "SEC-AWS-KEY" for d in res.diagnostics))

    # ------------------------------------------------------------------
    # 4. DependencyValidator Tests (Positive, Negative & Unevaluated CVE)
    # ------------------------------------------------------------------
    def test_dependency_validator_pinned_pass(self):
        manifest = {
            "requirements.txt": "fastapi==0.110.0\nuvicorn==0.28.0\n"
        }
        res = self.dep_val.validate(manifest)
        self.assertEqual(res.status, QualityStatus.NOT_EVALUATED)  # CVE Unevaluated
        self.assertFalse(res.checks_summary["cve_database_evaluated"])
        self.assertTrue(any(d.rule_id == "DEP-CVE-NOT-EVALUATED" for d in res.diagnostics))

    def test_dependency_validator_duplicate_conflict_rejection(self):
        manifest = {
            "requirements.txt": "fastapi==0.110.0\nfastapi==0.95.0\n"
        }
        res = self.dep_val.validate(manifest)
        self.assertFalse(res.accepted)
        self.assertEqual(res.status, QualityStatus.FAIL)
        self.assertTrue(any(d.rule_id == "DEP-DUPLICATE-CONFLICT" for d in res.diagnostics))

    def test_dependency_validator_unpinned_warning(self):
        manifest = {
            "requirements.txt": "requests==*\n"
        }
        res = self.dep_val.validate(manifest)
        self.assertTrue(any(d.rule_id == "DEP-UNPINNED-VERSION" for d in res.diagnostics))

    # ------------------------------------------------------------------
    # 5. QualityPipelineValidator Master Gate Tests
    # ------------------------------------------------------------------
    def test_pipeline_clean_manifest_accepted(self):
        manifest = {
            "README.md": "# Project Docs",
            "main.py": "def main(): print('hello')",
            "tests/test_main.py": "def test(): assert True"
        }
        ctx = GenerationContext(language="python", backend_framework="fastapi")
        audit_dict = self.pipeline_val.audit_and_accept_generated_artifacts(manifest, ctx)

        self.assertTrue(audit_dict["accepted"])
        self.assertTrue(audit_dict["checks_summary"]["generation_validator_pass"])
        self.assertTrue(audit_dict["checks_summary"]["architecture_validator_pass"])
        self.assertTrue(audit_dict["checks_summary"]["security_validator_pass"])
        self.assertTrue(audit_dict["checks_summary"]["dependency_validator_pass"])

    def test_pipeline_security_violation_rejected(self):
        manifest = {
            "README.md": "# Docs",
            "main.py": "eval('print(1)')",
            "tests/test_main.py": "def test(): pass"
        }
        audit_dict = self.pipeline_val.audit_and_accept_generated_artifacts(manifest)

        self.assertFalse(audit_dict["accepted"])
        self.assertEqual(audit_dict["status"], "FAIL")
        self.assertFalse(audit_dict["checks_summary"]["security_validator_pass"])

    def test_pipeline_architecture_violation_rejected(self):
        manifest = {
            "README.md": "# Docs",
            "domain/entity.py": "import infrastructure.database\nclass Entity: pass",
            "tests/test_main.py": "def test(): pass"
        }
        audit_dict = self.pipeline_val.audit_and_accept_generated_artifacts(manifest)

        self.assertFalse(audit_dict["accepted"])
        self.assertEqual(audit_dict["status"], "FAIL")
        self.assertFalse(audit_dict["checks_summary"]["architecture_validator_pass"])


if __name__ == "__main__":
    unittest.main()
