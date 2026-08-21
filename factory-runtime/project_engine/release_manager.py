import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class ReleasePackage:
    project_id: str
    version: str
    changelog: str
    release_notes: str
    deployment_checklist: List[str] = field(default_factory=list)
    rollback_plan: str = ""
    timestamp: float = field(default_factory=time.time)

class ReleaseManager:
    """
    Prepares production releases, release notes, changelogs, and rollback procedures.
    """
    def prepare_release(
        self,
        project_id: str,
        version: str,
        features_added: List[str],
        bug_fixes: List[str]
    ) -> ReleasePackage:
        changelog = f"## [{version}] - {time.strftime('%Y-%m-%d')}\n\n### Added\n"
        for f in features_added:
            changelog += f"- {f}\n"

        if bug_fixes:
            changelog += "\n### Fixed\n"
            for b in bug_fixes:
                changelog += f"- {b}\n"

        rel_notes = f"# Release Notes - Version {version}\n\nProduction release package for Project ID '{project_id}'."

        checklist = [
            "Verify all unit, integration, and E2E tests pass.",
            "Run security vulnerability scan on dependencies and container images.",
            "Confirm database migration scripts executed successfully.",
            "Verify environment secrets and API keys are populated in KeyVault.",
            "Trigger production deployment workflow."
        ]

        rollback = f"Rollback Procedure for Version {version}:\n1. Revert Git tag to previous version.\n2. Trigger rollback CI/CD workflow.\n3. Execute database down-migration script if applicable."

        return ReleasePackage(
            project_id=project_id,
            version=version,
            changelog=changelog,
            release_notes=rel_notes,
            deployment_checklist=checklist,
            rollback_plan=rollback
        )
