import re
from pathlib import Path
from typing import Dict, Any, List, Optional
from .plugin_manifest import PluginManifest

class PluginValidationError(Exception):
    pass

class PluginSecurityViolationError(Exception):
    pass

class PluginValidator:
    def __init__(self, allowed_workspace_root: Optional[Path] = None):
        self.allowed_workspace_root = allowed_workspace_root or Path(__file__).resolve().parent.parent.parent

    def validate_manifest(self, manifest: PluginManifest) -> bool:
        if not manifest.id:
            raise PluginValidationError("Plugin manifest is missing required field 'id'")
        if not manifest.name:
            raise PluginValidationError("Plugin manifest is missing required field 'name'")
        if not re.match(r"^[a-zA-Z0-9_-]+$", manifest.id):
            raise PluginValidationError(f"Invalid plugin id '{manifest.id}'. Must contain only alphanumeric, dash, or underscore.")
        return True

    def validate_entrypoint(self, plugin_dir: Path, manifest: PluginManifest) -> bool:
        entry_path = plugin_dir / manifest.entrypoint
        if not entry_path.exists():
            raise PluginValidationError(f"Plugin entrypoint file '{manifest.entrypoint}' does not exist in {plugin_dir}")
        return True

    def validate_security_sandbox(self, target_path: Path, manifest: PluginManifest) -> bool:
        """
        Validates target path access against allowed workspace root and manifest permissions.
        Prevents path traversal and unsafe filesystem operations.
        """
        try:
            resolved_target = target_path.resolve()
            resolved_root = self.allowed_workspace_root.resolve()

            # Check if resolved_target is within resolved_root
            if not str(resolved_target).startswith(str(resolved_root)):
                raise PluginSecurityViolationError(
                    f"Security Sandbox Violation: Plugin '{manifest.id}' attempted access outside workspace root: {resolved_target}"
                )

            # Enforce path permissions
            if "forbidden/*" in manifest.permissions and "forbidden" in resolved_target.parts:
                raise PluginSecurityViolationError(
                    f"Security Sandbox Violation: Access to forbidden directory denied for plugin '{manifest.id}'"
                )

            return True

        except Exception as e:
            if isinstance(e, PluginSecurityViolationError):
                raise e
            raise PluginSecurityViolationError(f"Security validation failed: {str(e)}")
