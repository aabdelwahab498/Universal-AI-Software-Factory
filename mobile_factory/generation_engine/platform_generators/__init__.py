"""
Platform Generators Package (v1.0.0)
Exposes FlutterApplicationGenerator, ReactApplicationGenerator, DotNetBackendGenerator, and FastAPIAIServiceGenerator.
"""

from __future__ import annotations

from mobile_factory.generation_engine.platform_generators.flutter_generator import FlutterApplicationGenerator
from mobile_factory.generation_engine.platform_generators.react_generator import ReactApplicationGenerator
from mobile_factory.generation_engine.platform_generators.dotnet_generator import DotNetBackendGenerator
from mobile_factory.generation_engine.platform_generators.fastapi_generator import FastAPIAIServiceGenerator

__all__ = [
    "FlutterApplicationGenerator",
    "ReactApplicationGenerator",
    "DotNetBackendGenerator",
    "FastAPIAIServiceGenerator",
]
