# factory_database/__init__.py
"""Canonical Database Factory for Universal AI Software Factory.
Owns database DDL schema, seed data, and migration code generation.
"""

from .database_generator import DatabaseCodeGenerator

__all__ = ["DatabaseCodeGenerator"]
