"""
Unit Tests for OpenAPIContractParser and CanonicalBackendSpecification (v1.0.0)
Validates OpenAPI 3.x document parsing, schema extraction, $ref resolution,
endpoint mapping, security handling, error validation, and factory compatibility.
"""

from __future__ import annotations
import json
import os
import sys
import unittest

sys.path.insert(0, ".")
sys.path.insert(0, "factory-runtime")

from adapters.openapi_adapter import OpenAPIContractParser, CanonicalBackendSpecification
from factory_backend.backend_generator import BackendCodeGenerator
from factory_python.python_generator import PythonBackendGenerator
from factory_database.database_generator import DatabaseCodeGenerator


class TestOpenAPIContractAdapter(unittest.TestCase):

    def setUp(self) -> None:
        self.parser = OpenAPIContractParser()
        self.sample_spec_dict = {
            "openapi": "3.0.3",
            "info": {
                "title": "E-Commerce API",
                "version": "1.0.0",
                "description": "Test E-Commerce specification"
            },
            "paths": {
                "/api/v1/products": {
                    "get": {
                        "summary": "List all products",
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
                    },
                    "post": {
                        "summary": "Create a product",
                        "requestBody": {
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/CreateProductRequest"}
                                }
                            }
                        },
                        "responses": {
                            "201": {
                                "description": "Created",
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
                "securitySchemes": {
                    "bearerAuth": {
                        "type": "http",
                        "scheme": "bearer",
                        "bearerFormat": "JWT"
                    }
                },
                "schemas": {
                    "Product": {
                        "type": "object",
                        "description": "Product domain entity",
                        "required": ["id", "name", "price"],
                        "properties": {
                            "id": {"type": "string", "format": "uuid", "x-primary-key": True},
                            "name": {"type": "string", "description": "Product title"},
                            "price": {"type": "number", "description": "Product price in USD"},
                            "is_active": {"type": "boolean", "default": True}
                        }
                    },
                    "CreateProductRequest": {
                        "type": "object",
                        "required": ["name", "price"],
                        "properties": {
                            "name": {"type": "string"},
                            "price": {"type": "number"}
                        }
                    }
                }
            },
            "security": [
                {"bearerAuth": []}
            ]
        }

    def test_parse_canonical_yaml_template_file(self) -> None:
        template_path = os.path.join("contracts", "api-contracts", "v1", "openapi_template.yaml")
        self.assertTrue(os.path.exists(template_path), "openapi_template.yaml must exist.")

        spec = self.parser.parse(template_path)
        self.assertIsInstance(spec, CanonicalBackendSpecification)
        self.assertEqual(spec.metadata["title"], "Universal Software Factory API Contract Template")
        self.assertEqual(spec.metadata["version"], "1.0.0")
        self.assertTrue(len(spec.entities) >= 1)
        self.assertEqual(spec.entities[0].entity_name, "HealthCheckResponse")
        self.assertEqual(len(spec.endpoints), 1)
        self.assertEqual(spec.endpoints[0].path, "/healthz")

    def test_parse_dict_and_json_string(self) -> None:
        # Dict parsing
        spec_dict_res = self.parser.parse(self.sample_spec_dict)
        self.assertEqual(len(spec_dict_res.entities), 2)
        self.assertEqual(spec_dict_res.metadata["title"], "E-Commerce API")

        # JSON String parsing
        json_str = json.dumps(self.sample_spec_dict)
        spec_json_res = self.parser.parse(json_str)
        self.assertEqual(len(spec_json_res.entities), 2)
        self.assertEqual(spec_json_res.metadata["title"], "E-Commerce API")

    def test_version_validation_rejection(self) -> None:
        # Missing openapi version
        invalid_spec = {"info": {"title": "No Version"}}
        with self.assertRaises(ValueError) as ctx:
            self.parser.parse(invalid_spec)
        self.assertIn("missing required 'openapi' version field", str(ctx.exception))

        # Unsupported OpenAPI version (Swagger 2.0)
        unsupported_spec = {"openapi": "2.0", "info": {"title": "Legacy"}}
        with self.assertRaises(ValueError) as ctx:
            self.parser.parse(unsupported_spec)
        self.assertIn("Unsupported OpenAPI version", str(ctx.exception))

    def test_schema_extraction_and_ref_resolution(self) -> None:
        spec = self.parser.parse(self.sample_spec_dict)
        entity_names = [e.entity_name for e in spec.entities]
        self.assertIn("Product", entity_names)
        self.assertIn("CreateProductRequest", entity_names)

        product_entity = next(e for e in spec.entities if e.entity_name == "Product")
        field_names = [f.field_name for f in product_entity.fields]
        self.assertIn("id", field_names)
        self.assertIn("name", field_names)
        self.assertIn("price", field_names)

        id_field = next(f for f in product_entity.fields if f.field_name == "id")
        self.assertEqual(id_field.field_type, "uuid")
        self.assertTrue(id_field.is_primary_key)
        self.assertTrue(id_field.is_required)

    def test_broken_ref_rejection(self) -> None:
        broken_ref_spec = {
            "openapi": "3.0.3",
            "info": {"title": "Broken Ref API"},
            "components": {
                "schemas": {
                    "Order": {
                        "type": "object",
                        "properties": {
                            "item": {"$ref": "#/components/schemas/NonExistent"}
                        }
                    }
                }
            }
        }
        with self.assertRaises(ValueError) as ctx:
            self.parser.parse(broken_ref_spec)
        self.assertIn("Broken local reference", str(ctx.exception))

    def test_endpoints_extraction(self) -> None:
        spec = self.parser.parse(self.sample_spec_dict)
        self.assertEqual(len(spec.endpoints), 2)
        methods = [ep.http_method for ep in spec.endpoints]
        self.assertIn("GET", methods)
        self.assertIn("POST", methods)

        post_ep = next(ep for ep in spec.endpoints if ep.http_method == "POST")
        self.assertEqual(post_ep.path, "/api/v1/products")
        self.assertEqual(post_ep.request_dto, "CreateProductRequest")
        self.assertEqual(post_ep.response_dto, "Product")
        self.assertTrue(post_ep.auth_required)

    def test_security_extraction(self) -> None:
        spec = self.parser.parse(self.sample_spec_dict)
        self.assertIn("bearerAuth", spec.security_spec["security_schemes"])
        self.assertEqual(spec.security_spec["security_schemes"]["bearerAuth"]["type"], "http")

    def test_factory_compatibility_with_canonical_spec(self) -> None:
        spec = self.parser.parse(self.sample_spec_dict)
        self.assertIsInstance(BackendCodeGenerator(spec), BackendCodeGenerator)
        self.assertIsInstance(PythonBackendGenerator(spec), PythonBackendGenerator)
        self.assertIsInstance(DatabaseCodeGenerator(spec), DatabaseCodeGenerator)

    def test_determinism(self) -> None:
        spec1 = self.parser.parse(self.sample_spec_dict)
        spec2 = self.parser.parse(self.sample_spec_dict)
        self.assertEqual(len(spec1.entities), len(spec2.entities))
        self.assertEqual(len(spec1.endpoints), len(spec2.endpoints))




if __name__ == "__main__":
    unittest.main()
