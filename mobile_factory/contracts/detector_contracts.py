"""
Architecture & State Management Detector Contracts (v1.0.0)
Defines abstract interfaces for detecting architectural patterns and state management frameworks in Flutter codebases.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from mobile_factory.models.project_profile import MobileProjectProfile
from mobile_factory.models.architecture_profile import ArchitectureProfile, StateManagementProfile
from mobile_factory.core.context import ExecutionContext


class IFlutterArchitectureDetector(ABC):
    """
    Interface: IFlutterArchitectureDetector

    Purpose:
        Analyzes directory layout and import graphs to classify the application's architectural pattern
        (Clean Architecture, Feature-Based, MVVM, MVC) and detect layer boundary violations.

    Responsibilities:
        - Detect layer boundaries (`domain/`, `data/`, `presentation/`, `features/`).
        - Evaluate layer independence rules (e.g. Domain layer must not import Data or Presentation).
        - Compute pattern confidence scores and list structural violations.

    Expected Inputs:
        - profile: MobileProjectProfile obtained from project scanning.
        - context: Active ExecutionContext tracking session state.

    Expected Outputs:
        - ArchitectureProfile containing pattern type, confidence score, and boundary violations.

    Dependencies:
        - mobile_factory.models.project_profile.MobileProjectProfile
        - mobile_factory.models.architecture_profile.ArchitectureProfile
        - mobile_factory.core.context.ExecutionContext

    Extension Points:
        - Custom pattern rules for hybrid or enterprise-specific Flutter project layouts.
    """

    @abstractmethod
    def detect_architecture(
        self,
        profile: MobileProjectProfile,
        context: ExecutionContext
    ) -> ArchitectureProfile:
        """
        Detects structural architectural patterns in a Flutter project profile.

        Args:
            profile: Topological project profile.
            context: Session execution context.

        Returns:
            ArchitectureProfile summarizing architectural pattern and health.
        """
        pass


class IStateManagementDetector(ABC):
    """
    Interface: IStateManagementDetector

    Purpose:
        Scans Dart files and dependencies to identify active state management frameworks (Riverpod, BLoC, Cubit, Provider).

    Responsibilities:
        - Detect active state management package dependencies in `pubspec.yaml`.
        - Identify state management base classes (`StateNotifier`, `Bloc`, `Cubit`, `Notifier`).
        - Determine whether code generation tools (`riverpod_generator`, `build_runner`) are utilized.

    Expected Inputs:
        - profile: MobileProjectProfile obtained from project scanning.
        - context: Active ExecutionContext tracking session state.

    Expected Outputs:
        - StateManagementProfile detailing primary framework, codegen usage, and class names.

    Dependencies:
        - mobile_factory.models.project_profile.MobileProjectProfile
        - mobile_factory.models.architecture_profile.StateManagementProfile
        - mobile_factory.core.context.ExecutionContext

    Extension Points:
        - Custom state management detectors for proprietary or novel state management libraries.
    """

    @abstractmethod
    def detect_state_management(
        self,
        profile: MobileProjectProfile,
        context: ExecutionContext
    ) -> StateManagementProfile:
        """
        Detects state management frameworks utilized in a Flutter project profile.

        Args:
            profile: Topological project profile.
            context: Session execution context.

        Returns:
            StateManagementProfile detailing detected frameworks and reactive patterns.
        """
        pass
