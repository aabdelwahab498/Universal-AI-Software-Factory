from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class UIComponent:
    name: str
    component_type: str  # Page, Container, Component, Atom
    props: List[str] = field(default_factory=list)

@dataclass
class FrontendPlan:
    framework: str
    state_management: str
    screens: List[str] = field(default_factory=list)
    components: List[UIComponent] = field(default_factory=list)

class FrontendPlanner:
    """
    Generates UI component hierarchies, state management strategies, and frontend routing plans.
    """
    def plan_frontend(self, framework: str = "React") -> FrontendPlan:
        comps = [
            UIComponent(name="Navbar", component_type="Container", props=["currentUser", "onLogout"]),
            UIComponent(name="ProjectCard", component_type="Component", props=["project", "onClick"]),
            UIComponent(name="PrimaryButton", component_type="Atom", props=["label", "onClick", "disabled"])
        ]

        return FrontendPlan(
            framework=framework,
            state_management="Zustand / Redux Toolkit",
            screens=["LoginScreen", "DashboardScreen", "ProjectDetailScreen", "SettingsScreen"],
            components=comps
        )
