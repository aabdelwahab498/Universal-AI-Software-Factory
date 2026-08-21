"""
Factory Workspace & Developer Operating Environment v0.14.0
Primary IDE and developer operating environment for the Universal AI Software Factory.
Communicates exclusively with ControlEngine (v0.13).
"""

from .workspace_api import WorkspaceAPI
from .workspace_manager import WorkspaceManager
from .workspace_session import WorkspaceSession
from .project_explorer import ProjectExplorer
from .command_center import CommandCenter
from .workspace_router import WorkspaceRouter
from .ai_console import AIConsole
from .activity_center import ActivityCenter
from .notification_center import NotificationCenter
from .output_console import OutputConsole
from .terminal_manager import TerminalManager

from .task_dashboard import TaskDashboard
from .workflow_dashboard import WorkflowDashboard
from .agent_dashboard import AgentDashboard
from .provider_dashboard import ProviderDashboard
from .security_dashboard import SecurityDashboard
from .evolution_dashboard import EvolutionDashboard
from .project_dashboard import ProjectDashboard
from .runtime_dashboard import RuntimeDashboard
from .logs_dashboard import LogsDashboard
from .metrics_dashboard import MetricsDashboard

from .settings_manager import SettingsManager
from .preferences import UserPreferences
from .shortcuts import KeyboardShortcutsManager
from .layout_manager import LayoutManager
from .panel_manager import PanelManager
from .window_manager import WindowManager
from .command_palette import CommandPalette
from .search_engine import WorkspaceSearchEngine
from .navigation_history import NavigationHistory

__version__ = "0.14.0"
