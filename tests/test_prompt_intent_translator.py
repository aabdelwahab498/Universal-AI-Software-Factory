"""
Unit & Security Tests for PromptIntentTranslator Engine (v1.0.0)
Phase B Verification Test Suite for Step 4.7
"""

from __future__ import annotations
import unittest
from typing import Dict, Any

import mobile_factory.code_generation.models

from project_engine.prompt_intent_translator import (
    PromptIntentTranslator,
    ProjectIntentResult,
    IntentClassification,
)
from project_engine.project_intelligence import ProjectIntelligence
from models.project_spec import FullStackProjectSpecification
from orchestration.master_factory import MasterApplicationFactory


class TestPromptIntentTranslator(unittest.TestCase):
    """Test suite verifying natural-language brief translation into FullStackProjectSpecification."""

    def setUp(self):
        self.translator = PromptIntentTranslator()

    def test_valid_natural_language_brief_conversion(self):
        """Test translating a valid natural-language brief into a validated FullStackProjectSpecification."""
        brief = "Build an enterprise CRM web application called EnterpriseCRM for managing Customers and Tickets with JWT auth and Gemini AI."
        result = self.translator.translate_brief(brief, project_name="EnterpriseCRM")

        self.assertTrue(result.is_valid)
        self.assertEqual(result.spec.project_name, "EnterpriseCRM")
        self.assertTrue(isinstance(result.spec, FullStackProjectSpecification))

        # Check domain entities
        entity_names = {e.entity_name for e in result.spec.domain.entities}
        self.assertIn("Customer", entity_names)
        self.assertIn("Ticket", entity_names)

        # Check classification
        self.assertIn("Authentication (JWT)", result.classification.required)
        self.assertIn("AI Capability (Gemini)", result.classification.required)

    def test_incomplete_or_empty_brief_rejection(self):
        """Test truthful rejection of empty or ambiguous project briefs."""
        with self.assertRaises(ValueError) as ctx:
            self.translator.translate_brief("")
        self.assertIn("cannot be empty", str(ctx.exception))

        with self.assertRaises(ValueError) as ctx:
            self.translator.translate_brief("   \n\t   ")
        self.assertIn("cannot be empty", str(ctx.exception))

        with self.assertRaises(ValueError) as ctx:
            self.translator.translate_brief("app")
        self.assertIn("ambiguous or incomplete", str(ctx.exception))

    def test_secret_leak_rejection_in_brief(self):
        """Test truthful rejection of raw API keys or passwords in prompt brief."""
        secret_brief = "Build a web app for project secure with key sk-1234567890abcdef1234567890 for API access"
        with self.assertRaises(ValueError) as ctx:
            self.translator.translate_brief(secret_brief)
        self.assertIn("Forbidden raw secret", str(ctx.exception))

    def test_unsupported_technology_rejection(self):
        """Test truthful rejection when brief requests unsupported technologies."""
        unsupported_brief = "Build an enterprise system using PHP and Laravel with Ruby on Rails and Oracle DB."
        with self.assertRaises(ValueError) as ctx:
            self.translator.translate_brief(unsupported_brief)
        self.assertIn("Unsupported technology stack requested", str(ctx.exception))

    def test_explicit_csharp_aspnet_and_sqlserver_preservation(self):
        """Test explicit backend (C# ASP.NET Core) and database (SQL Server) specification preservation."""
        brief = "Build a backend service in C# ASP.NET Core with SQL Server database for Orders and Customers."
        result = self.translator.translate_brief(brief, project_name="NetCoreApp")

        self.assertEqual(result.spec.backend.language, "csharp")
        self.assertEqual(result.spec.backend.framework, "aspnet_core")
        self.assertEqual(result.spec.database.engine, "sqlserver")
        self.assertIn("Backend: C# ASP.NET Core", result.classification.required)
        self.assertIn("Database: SQL Server", result.classification.required)

    def test_explicit_flutter_mobile_preservation(self):
        """Test explicit mobile client (Flutter Dart) specification preservation."""
        brief = "Create a Flutter mobile application for tracking Tasks and Users with backend API."
        result = self.translator.translate_brief(brief, project_name="TaskMobileApp")

        self.assertEqual(len(result.spec.clients), 1)  # Flutter client
        client_frameworks = {c.framework for c in result.spec.clients}
        self.assertIn("flutter", client_frameworks)
        self.assertIn("Client: Flutter Mobile", result.classification.required)

    def test_project_intelligence_integration(self):
        """Test calling create_spec_from_brief via ProjectIntelligence master facade."""
        pi = ProjectIntelligence()
        brief = "Build a web dashboard for managing Products and Invoices with Python FastAPI and PostgreSQL."
        result = pi.create_spec_from_brief(brief, project_name="InventoryMaster")

        self.assertTrue(result.is_valid)
        self.assertEqual(result.spec.project_name, "InventoryMaster")
        self.assertEqual(result.spec.backend.language, "python")
        self.assertEqual(result.spec.backend.framework, "fastapi")
        self.assertEqual(result.spec.database.engine, "postgresql")

    def test_generated_spec_consumed_by_master_factory(self):
        """Test that generated specification from brief can be created as an execution plan in MasterApplicationFactory."""
        pi = ProjectIntelligence()
        brief = "Build a full-stack SaaS application named SaaSManager for Accounts and Users with JWT auth."
        intent_res = pi.create_spec_from_brief(brief, project_name="SaaSManager")

        factory = MasterApplicationFactory()
        plan = factory.create_execution_plan(intent_res.spec)
        self.assertEqual(len(plan.steps), 9)
        self.assertEqual(plan.spec_name, "SaaSManager")


if __name__ == "__main__":
    unittest.main()
