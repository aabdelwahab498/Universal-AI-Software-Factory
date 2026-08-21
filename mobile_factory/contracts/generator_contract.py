"""
IMobileCodeGenerator Abstract Contract (v1.0.0)
Defines the public interface for synthesizing production-grade Flutter/Dart codebases from specifications.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from mobile_factory.models.generation_models import GenerationRequest, GenerationResult
from mobile_factory.core.context import ExecutionContext


class IMobileCodeGenerator(ABC):
    """
    Interface: IMobileCodeGenerator

    Purpose:
        Synthesizes complete, production-grade Flutter 3.x / Dart 3.x source code structures
        based on input specifications, OpenAPI backend profiles, and architecture rules.

    Responsibilities:
        - Generate Flutter Clean Architecture directory structures (`domain/`, `data/`, `presentation/`).
        - Synthesize type-safe Retrofit/Dio HTTP clients and Freezed DTO models.
        - Produce Riverpod Notifiers or BLoC state components for state management.
        - Emit Material 3 responsive UI widgets and GoRouter navigation tables.

    Expected Inputs:
        - request: GenerationRequest containing project parameters, screens spec, and API profiles.
        - context: Active ExecutionContext tracking session state.

    Expected Outputs:
        - GenerationResult detailing success status, relative file path dictionary, and diagnostics.

    Dependencies:
        - mobile_factory.models.generation_models.GenerationRequest
        - mobile_factory.models.generation_models.GenerationResult
        - mobile_factory.core.context.ExecutionContext

    Extension Points:
        - Modular generator plugins for specialized UI design systems, custom state management, or alternative networking libraries.
    """

    @abstractmethod
    def generate_mobile_project(
        self,
        request: GenerationRequest,
        context: ExecutionContext
    ) -> GenerationResult:
        """
        Synthesizes a complete Flutter application codebase from a generation request.

        Args:
            request: Specification parameters for code generation.
            context: Session execution context.

        Returns:
            GenerationResult containing generated relative file contents and diagnostic metadata.
        """
        pass
