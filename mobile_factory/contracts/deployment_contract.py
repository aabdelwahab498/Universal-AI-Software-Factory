"""
IMobileDeploymentProvider Abstract Contract (v1.0.0)
Defines the public interface for native Android/iOS mobile compilation and Fastlane deployment.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path
from mobile_factory.models.deployment_profile import DeploymentProfile, BuildArtifact
from mobile_factory.core.context import ExecutionContext


class IMobileDeploymentProvider(ABC):
    """
    Interface: IMobileDeploymentProvider

    Purpose:
        Orchestrates native mobile compilation (Gradle APK/AAB for Android, Xcode IPA for iOS)
        and Fastlane automated deployment pipeline integration.

    Responsibilities:
        - Trigger native mobile builds (`flutter build apk`, `flutter build appbundle`, `flutter build ipa`).
        - Manage build signing configurations and environment secrets.
        - Trigger Fastlane lane executions for App Store, Google Play, and Firebase App Distribution.

    Expected Inputs:
        - project_path: Path to root Flutter project directory.
        - profile: DeploymentProfile specifying target tracks, build options, and credentials.
        - context: Active ExecutionContext tracking session state.

    Expected Outputs:
        - BuildArtifact containing output binary file path, size, platform, and version metadata.

    Dependencies:
        - mobile_factory.models.deployment_profile.DeploymentProfile
        - mobile_factory.models.deployment_profile.BuildArtifact
        - mobile_factory.core.context.ExecutionContext

    Extension Points:
        - Custom deployment providers for enterprise MDM (Mobile Device Management) or private artifact registries.
    """

    @abstractmethod
    def build_artifact(
        self,
        project_path: Path,
        profile: DeploymentProfile,
        context: ExecutionContext
    ) -> BuildArtifact:
        """
        Triggers native compilation and returns a compiled BuildArtifact object.

        Args:
            project_path: Path to Flutter project root.
            profile: Deployment configuration profile.
            context: Session execution context.

        Returns:
            BuildArtifact describing compiled binary location and metadata.
        """
        pass
