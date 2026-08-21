"""
Unit & Security Tests for FullStackProjectSpecification Model (v1.0.0)
Phase 4.3 — Verification Test Suite
"""

from __future__ import annotations
import ast
import json
import unittest
from typing import Dict, Any

from models.project_spec import (
    FullStackProjectSpecification,
    DomainSpecification,
    DomainEntity,
    DomainEntityField,
    DomainEntityRelationship,
    ClientSpecification,
    BackendSpecification,
    DatabaseSpecification,
    AuthSpecification,
    AISpecification,
    InfrastructureSpecification,
    DeploymentSpecification,
    GenerationPolicy,
)


class TestFullStackProjectSpecification(unittest.TestCase):
    """Test suite for FullStackProjectSpecification validation, security, and serialization."""

    def test_valid_minimal_specification(self):
        """Test constructing and validating a minimal project specification."""
        spec = FullStackProjectSpecification(project_name="MinimalApp")
        spec.validate()
        self.assertEqual(spec.project_name, "MinimalApp")
        self.assertEqual(spec.spec_version, "1.0.0")

    def test_valid_full_specification(self):
        """Test constructing a fully populated project specification."""
        spec = FullStackProjectSpecification(
            project_name="ECommerceApp",
            description="Full-stack multi-platform ecommerce platform",
            spec_version="1.0.0",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="User",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("email", "string", is_required=True),
                        ],
                    ),
                    DomainEntity(
                        entity_name="Order",
                        fields=[
                            DomainEntityField("id", "uuid", is_primary_key=True),
                            DomainEntityField("total", "double", is_required=True),
                        ],
                    ),
                ],
                relationships=[
                    DomainEntityRelationship(
                        from_entity="Order",
                        to_entity="User",
                        relationship_type="one_to_many",
                        foreign_key="user_id",
                    )
                ],
            ),
            clients=[
                ClientSpecification(
                    platform="web",
                    framework="react",
                    language="typescript",
                    api_client_strategy="axios",
                    state_management="zustand",
                )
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
            auth=AuthSpecification(enabled=True, type="jwt", header_name="Authorization"),
            ai=AISpecification(enabled=True, capabilities=["text_generation"], provider="gemini"),
            infrastructure=InfrastructureSpecification(cache_provider="redis", object_storage="s3"),
            deployment=DeploymentSpecification(target="docker_compose", ports={"api": 8000, "db": 5432}),
            generation_policy=GenerationPolicy(deterministic=True, overwrite=True, strict_mode=True),
        )
        spec.validate()
        self.assertEqual(spec.domain.entities[0].entity_name, "User")
        self.assertEqual(len(spec.domain.relationships), 1)

    def test_default_values(self):
        """Test default specification values."""
        spec = FullStackProjectSpecification(project_name="DefaultApp")
        self.assertEqual(spec.backend.language, "python")
        self.assertEqual(spec.backend.framework, "fastapi")
        self.assertEqual(spec.database.engine, "postgresql")
        self.assertEqual(spec.clients[0].framework, "react")

    def test_project_name_validation(self):
        """Test that empty or whitespace project names are rejected."""
        spec = FullStackProjectSpecification(project_name="")
        with self.assertRaises(ValueError):
            spec.validate()

        spec_space = FullStackProjectSpecification(project_name="   ")
        with self.assertRaises(ValueError):
            spec_space.validate()

    def test_client_framework_language_validation(self):
        """Test invalid client technology combinations."""
        # Flutter with TypeScript (invalid)
        spec_flutter = FullStackProjectSpecification(
            project_name="BadClient",
            clients=[ClientSpecification(framework="flutter", language="typescript")],
        )
        with self.assertRaises(ValueError):
            spec_flutter.validate()

        # React with Dart (invalid)
        spec_react = FullStackProjectSpecification(
            project_name="BadClient2",
            clients=[ClientSpecification(framework="react", language="dart")],
        )
        with self.assertRaises(ValueError):
            spec_react.validate()

    def test_backend_language_framework_validation(self):
        """Test invalid backend language/framework combinations."""
        spec_bad = FullStackProjectSpecification(
            project_name="BadBackend",
            backend=BackendSpecification(language="csharp", framework="fastapi"),
        )
        with self.assertRaises(ValueError):
            spec_bad.validate()

    def test_database_compatibility(self):
        """Test invalid database engine/migration strategy combinations."""
        spec_bad_db = FullStackProjectSpecification(
            project_name="BadDb",
            database=DatabaseSpecification(engine="sqlserver", migration_strategy="alembic"),
        )
        with self.assertRaises(ValueError):
            spec_bad_db.validate()

    def test_duplicate_entities(self):
        """Test that duplicate entity names in domain specification raise ValueError."""
        spec = FullStackProjectSpecification(
            project_name="DupEntityApp",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(entity_name="Product"),
                    DomainEntity(entity_name="product"),  # Case-insensitive duplicate
                ]
            ),
        )
        with self.assertRaises(ValueError):
            spec.validate()

    def test_duplicate_fields(self):
        """Test that duplicate field names within an entity raise ValueError."""
        spec = FullStackProjectSpecification(
            project_name="DupFieldApp",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="Item",
                        fields=[
                            DomainEntityField("sku", "string"),
                            DomainEntityField("SKU", "string"),  # Case-insensitive duplicate
                        ],
                    )
                ]
            ),
        )
        with self.assertRaises(ValueError):
            spec.validate()

    def test_invalid_relationship_references(self):
        """Test relationship referencing non-existent entity."""
        spec = FullStackProjectSpecification(
            project_name="BadRelApp",
            domain=DomainSpecification(
                entities=[DomainEntity(entity_name="User")],
                relationships=[
                    DomainEntityRelationship(
                        from_entity="User",
                        to_entity="NonExistentEntity",
                        relationship_type="one_to_many",
                    )
                ],
            ),
        )
        with self.assertRaises(ValueError):
            spec.validate()

    def test_unsupported_technologies(self):
        """Test that unsupported client or backend values are rejected."""
        spec = FullStackProjectSpecification(
            project_name="UnsupportedApp",
            clients=[ClientSpecification(platform="quantum_computing")],
        )
        with self.assertRaises(ValueError):
            spec.validate()

    def test_secret_rejection_api_key(self):
        """Test that OpenAI/Gemini sk- API key patterns are rejected."""
        spec = FullStackProjectSpecification(
            project_name="SecretLeakApp",
            description="Using key sk-123456789012345678901234567890123456",
        )
        with self.assertRaises(ValueError):
            spec.validate()

    def test_secret_rejection_bearer_token(self):
        """Test that raw Bearer token strings are rejected."""
        spec = FullStackProjectSpecification(
            project_name="BearerApp",
            description="Header Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.e30.secret",
        )
        with self.assertRaises(ValueError):
            spec.validate()

    def test_secret_rejection_connection_string(self):
        """Test that database connection strings with passwords are rejected."""
        spec = FullStackProjectSpecification(
            project_name="ConnStringApp",
            description="Database URI postgresql://admin:secretpassword123@localhost:5432/db",
        )
        with self.assertRaises(ValueError):
            spec.validate()

    def test_deterministic_dict_serialization(self):
        """Test that to_dict() produces deterministic sorted output keys."""
        spec1 = FullStackProjectSpecification(project_name="DeterministicApp")
        spec2 = FullStackProjectSpecification(project_name="DeterministicApp")
        self.assertEqual(spec1.to_dict(), spec2.to_dict())

    def test_deterministic_json_serialization(self):
        """Test that to_json() produces byte-identical JSON strings."""
        spec1 = FullStackProjectSpecification(project_name="JsonApp")
        spec2 = FullStackProjectSpecification(project_name="JsonApp")
        self.assertEqual(spec1.to_json(), spec2.to_json())

    def test_safe_independent_defaults(self):
        """Test that default list factories do not share state between instances."""
        spec1 = FullStackProjectSpecification(project_name="App1")
        spec2 = FullStackProjectSpecification(project_name="App2")

        spec1.domain.entities.append(DomainEntity(entity_name="CustomEntity"))
        self.assertEqual(len(spec1.domain.entities), 1)
        self.assertEqual(len(spec2.domain.entities), 0)

    def test_round_trip_serialization(self):
        """Test round-trip from_dict(spec.to_dict())."""
        original = FullStackProjectSpecification(
            project_name="RoundTripApp",
            domain=DomainSpecification(
                entities=[
                    DomainEntity(
                        entity_name="Customer",
                        fields=[DomainEntityField("id", "uuid", is_primary_key=True)],
                    )
                ]
            ),
        )
        dict_rep = original.to_dict()
        reconstructed = FullStackProjectSpecification.from_dict(dict_rep)
        self.assertEqual(reconstructed.project_name, original.project_name)
        self.assertEqual(
            reconstructed.domain.entities[0].entity_name,
            original.domain.entities[0].entity_name,
        )

    def test_repr_security_audit(self):
        """Test __repr__ includes project_name and version, but zero sensitive data."""
        spec = FullStackProjectSpecification(project_name="ReprApp")
        repr_str = repr(spec)
        self.assertIn("ReprApp", repr_str)
        self.assertIn("1.0.0", repr_str)
        self.assertNotIn("password", repr_str)

    def test_version_validation(self):
        """Test empty spec_version raises ValueError."""
        spec = FullStackProjectSpecification(project_name="VerApp", spec_version="")
        with self.assertRaises(ValueError):
            spec.validate()

    def test_generation_policy_defaults(self):
        """Test default generation policy flags."""
        spec = FullStackProjectSpecification(project_name="PolicyApp")
        self.assertTrue(spec.generation_policy.deterministic)
        self.assertTrue(spec.generation_policy.overwrite)
        self.assertTrue(spec.generation_policy.strict_mode)

    def test_ast_import_boundary_audit(self):
        """AST audit: prove project_spec.py has ZERO imports from forbidden factory packages."""
        with open("factory-runtime/models/project_spec.py", "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())

        forbidden = [
            "factory_backend",
            "factory_python",
            "factory_database",
            "client_analysis",
            "factory_frontend",
            "factory_mobile",
            "mobile_factory",
            "ContractBackendIntegrator",
        ]

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    for f in forbidden:
                        self.assertNotIn(
                            f, alias.name, f"Forbidden import '{alias.name}' found in project_spec.py"
                        )
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    for f in forbidden:
                        self.assertNotIn(
                            f, node.module, f"Forbidden import from '{node.module}' found in project_spec.py"
                        )

    def test_ast_duplicate_definition_audit(self):
        """AST audit: prove FullStackProjectSpecification is defined exactly ONCE in project_spec.py."""
        with open("factory-runtime/models/project_spec.py", "r", encoding="utf-8") as f:
            tree = ast.parse(f.read())

        class_defs = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        count = class_defs.count("FullStackProjectSpecification")
        self.assertEqual(count, 1, "FullStackProjectSpecification must be defined exactly once.")


if __name__ == "__main__":
    unittest.main()
