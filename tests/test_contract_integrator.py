"""
Unit and Golden Parity Tests for ContractBackendIntegrator (v1.0.0)
Validates Direct Mode, Contract Mode, Golden Parity equivalence (Direct == Contract),
determinism, error handling, frontend decoupling, dependency direction, and AST uniqueness.
"""

from __future__ import annotations
import ast
import json
import os
import sys
import unittest
from typing import List

sys.path.insert(0, ".")
sys.path.insert(0, "factory-runtime")

from integration.contract_integrator import ContractBackendIntegrator, ContractIntegrationResult
from mobile_factory.code_generation.models import DomainEntity, DomainEntityField


class TestContractBackendIntegrator(unittest.TestCase):

    def setUp(self) -> None:
        self.integrator = ContractBackendIntegrator()
        self.project_name = "GoldenParityStore"

        # 1. Direct Mode Input
        self.product_entity = DomainEntity(
            entity_name="Product",
            fields=[
                DomainEntityField(field_name="id", field_type="uuid", is_required=True, is_primary_key=True),
                DomainEntityField(field_name="name", field_type="string", is_required=True),
                DomainEntityField(field_name="price", field_type="double", is_required=True),
            ],
            description="Product domain entity"
        )
        self.direct_entities = [self.product_entity]

        # 2. Equivalent OpenAPI Contract Source
        self.openapi_dict = {
            "openapi": "3.0.3",
            "info": {
                "title": "GoldenParityStore API",
                "version": "1.0.0",
                "description": "Store API Specification"
            },
            "paths": {
                "/api/v1/products": {
                    "get": {
                        "summary": "Get all products",
                        "responses": {
                            "200": {
                                "description": "Success",
                                "content": {
                                    "application/json": {
                                        "schema": {"$ref": "#/components/schemas/Product"}
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "components": {
                "schemas": {
                    "Product": {
                        "type": "object",
                        "description": "Product domain entity",
                        "required": ["id", "name", "price"],
                        "properties": {
                            "id": {"type": "string", "format": "uuid", "x-primary-key": True},
                            "name": {"type": "string"},
                            "price": {"type": "number"}
                        }
                    }
                }
            }
        }

    def test_direct_mode_generation(self) -> None:
        result = self.integrator.generate_system_from_entities(self.project_name, self.direct_entities)
        self.assertIsInstance(result, ContractIntegrationResult)
        self.assertEqual(result.metadata["mode"], "direct")
        self.assertTrue(len(result.csharp_files) > 5)
        self.assertTrue(len(result.python_files) > 5)
        self.assertTrue(len(result.database_files) >= 3)

    def test_contract_mode_generation(self) -> None:
        result = self.integrator.generate_system_from_contract(self.project_name, self.openapi_dict)
        self.assertIsInstance(result, ContractIntegrationResult)
        self.assertEqual(result.metadata["mode"], "contract")
        self.assertIsNotNone(result.canonical_spec)
        self.assertTrue(len(result.csharp_files) > 5)
        self.assertTrue(len(result.python_files) > 5)
        self.assertTrue(len(result.database_files) >= 3)

    def test_golden_output_parity_equivalence(self) -> None:
        """
        GOLDEN PARITY: Verifies that Direct Mode output and Contract Mode output
        are 100% byte-for-byte identical when provided equivalent specifications.
        """
        direct_result = self.integrator.generate_system_from_entities(self.project_name, self.direct_entities)
        contract_result = self.integrator.generate_system_from_contract(self.project_name, self.openapi_dict)

        # 1. Compare C# File Path Sets and Content
        direct_cs_paths = [f.path for f in direct_result.csharp_files]
        contract_cs_paths = [f.path for f in contract_result.csharp_files]
        self.assertEqual(direct_cs_paths, contract_cs_paths, "C# generated file path sets must match.")

        for d_file, c_file in zip(direct_result.csharp_files, contract_result.csharp_files):
            self.assertEqual(d_file.path, c_file.path)
            self.assertEqual(d_file.content, c_file.content, f"Content mismatch in C# file: {d_file.path}")

        # 2. Compare Python File Path Sets and Content
        direct_py_paths = [f.path for f in direct_result.python_files]
        contract_py_paths = [f.path for f in contract_result.python_files]
        self.assertEqual(direct_py_paths, contract_py_paths, "Python generated file path sets must match.")

        for d_file, c_file in zip(direct_result.python_files, contract_result.python_files):
            self.assertEqual(d_file.path, c_file.path)
            self.assertEqual(d_file.content, c_file.content, f"Content mismatch in Python file: {d_file.path}")

        # 3. Compare Database File Path Sets and Content
        direct_db_paths = [f.path for f in direct_result.database_files]
        contract_db_paths = [f.path for f in contract_result.database_files]
        self.assertEqual(direct_db_paths, contract_db_paths, "Database generated file path sets must match.")

        for d_file, c_file in zip(direct_result.database_files, contract_result.database_files):
            self.assertEqual(d_file.path, c_file.path)
            self.assertEqual(d_file.content, c_file.content, f"Content mismatch in Database file: {d_file.path}")

    def test_determinism(self) -> None:
        res1 = self.integrator.generate_system_from_contract(self.project_name, self.openapi_dict)
        res2 = self.integrator.generate_system_from_contract(self.project_name, self.openapi_dict)

        self.assertEqual([f.path for f in res1.all_files], [f.path for f in res2.all_files])
        self.assertEqual([f.content for f in res1.all_files], [f.content for f in res2.all_files])

    def test_invalid_contract_handling(self) -> None:
        with self.assertRaises(ValueError):
            self.integrator.generate_system_from_contract(self.project_name, {"invalid": "schema"})

    def test_unsupported_openapi_version_handling(self) -> None:
        bad_version_dict = self.openapi_dict.copy()
        bad_version_dict["openapi"] = "2.0.0"
        with self.assertRaises(ValueError):
            self.integrator.generate_system_from_contract(self.project_name, bad_version_dict)

    def test_target_factory_filtering(self) -> None:
        # Generate Python only
        py_only = self.integrator.generate_system_from_contract(self.project_name, self.openapi_dict, targets=["python"])
        self.assertEqual(len(py_only.csharp_files), 0)
        self.assertTrue(len(py_only.python_files) > 0)
        self.assertEqual(len(py_only.database_files), 0)

        # Generate Database only
        db_only = self.integrator.generate_system_from_contract(self.project_name, self.openapi_dict, targets=["database"])
        self.assertEqual(len(db_only.csharp_files), 0)
        self.assertEqual(len(db_only.python_files), 0)
        self.assertTrue(len(db_only.database_files) > 0)

    def test_frontend_decoupling_audit(self) -> None:
        """Verifies zero frontend imports in backend factories and integration layer."""
        forbidden_terms = ["react", "vite", "tanstack", "lovable", "flutter", "dart", "unity", "unreal"]
        
        target_files = [
            "factory-runtime/integration/contract_integrator.py",
            "factory_backend/backend_generator.py",
            "factory_python/python_generator.py",
            "factory_database/database_generator.py"
        ]

        for rel_path in target_files:
            abs_path = os.path.abspath(rel_path)
            self.assertTrue(os.path.exists(abs_path), f"File must exist: {rel_path}")
            with open(abs_path, "r", encoding="utf-8") as f:
                content = f.read().lower()
                for term in forbidden_terms:
                    self.assertNotIn(f"import {term}", content, f"Forbidden import '{term}' in {rel_path}")
                    self.assertNotIn(f"from {term}", content, f"Forbidden import '{term}' in {rel_path}")

    def test_factory_python_does_not_import_factory_ai(self) -> None:
        py_gen_file = os.path.abspath("factory_python/python_generator.py")
        with open(py_gen_file, "r", encoding="utf-8") as f:
            content = f.read()
            self.assertNotIn("factory_ai", content, "factory_python must NOT import factory_ai")

    def test_ast_duplicate_implementation_audit(self) -> None:
        """Verifies exactly 1 implementation of ContractBackendIntegrator exists in AST."""
        class_count = 0
        for root_dir, _, files in os.walk("."):
            if "node_modules" in root_dir or ".venv" in root_dir:
                continue
            for file in files:
                if file.endswith(".py") and not file.startswith("test_"):
                    path = os.path.join(root_dir, file)
                    try:
                        with open(path, "r", encoding="utf-8") as f:
                            tree = ast.parse(f.read(), filename=path)
                            for node in ast.walk(tree):
                                if isinstance(node, ast.ClassDef) and node.name == "ContractBackendIntegrator":
                                    class_count += 1
                    except Exception:
                        pass
        self.assertEqual(class_count, 1, f"Expected exactly 1 ContractBackendIntegrator class, found {class_count}")


if __name__ == "__main__":
    unittest.main()
