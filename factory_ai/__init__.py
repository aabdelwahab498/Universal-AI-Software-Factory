# factory_ai/__init__.py
"""Canonical AI Factory for Universal AI Software Factory.
Owns FastAPI microservices and AI agent code generation.
"""

from .fastapi_generator import FastAPICodeGenerator

__all__ = ["FastAPICodeGenerator"]
