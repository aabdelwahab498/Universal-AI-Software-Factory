"""
Plugin SDK & Extension Framework Package for Universal AI Software Factory.
"""
from .plugin_manifest import PluginManifest
from .extension_points import ExtensionPointType, ExtensionItem, ExtensionPointRegistry
from .plugin_lifecycle import PluginLifecycleState, PluginLifecycleManager, InvalidPluginTransitionError
from .plugin_validator import PluginValidator, PluginValidationError, PluginSecurityViolationError
from .plugin_installer import PluginInstaller, PluginDependencyError
from .plugin_registry import PluginRegistry
from .plugin_loader import PluginLoader, PluginLoaderError
from .plugin_marketplace import MarketplacePackage, PluginMarketplace
from .plugin_manager import PluginManager

from .sdk.base_plugin import BasePluginSDK
from .sdk.base_agent_plugin import BaseAgentPlugin
from .sdk.base_provider_plugin import BaseProviderPlugin
from .sdk.base_command_plugin import BaseCommandPlugin
from .sdk.base_workflow_plugin import BaseWorkflowPlugin
from .sdk.base_tool_plugin import BaseToolPlugin
from .sdk.base_template_plugin import BaseTemplatePlugin

__all__ = [
    "PluginManifest",
    "ExtensionPointType",
    "ExtensionItem",
    "ExtensionPointRegistry",
    "PluginLifecycleState",
    "PluginLifecycleManager",
    "InvalidPluginTransitionError",
    "PluginValidator",
    "PluginValidationError",
    "PluginSecurityViolationError",
    "PluginInstaller",
    "PluginDependencyError",
    "PluginRegistry",
    "PluginLoader",
    "PluginLoaderError",
    "MarketplacePackage",
    "PluginMarketplace",
    "PluginManager",
    "BasePluginSDK",
    "BaseAgentPlugin",
    "BaseProviderPlugin",
    "BaseCommandPlugin",
    "BaseWorkflowPlugin",
    "BaseToolPlugin",
    "BaseTemplatePlugin"
]
