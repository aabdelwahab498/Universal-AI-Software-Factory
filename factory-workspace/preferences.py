"""
User Preferences (v0.14.0)
User preferences container for IDE themes (dark/light), typography, auto-save settings,
and UI defaults.
"""

from typing import Dict, Any, Optional


class UserPreferences:
    """
    Manages developer IDE theme and visual customization preferences.
    """

    VALID_THEMES = ["dark", "light", "high_contrast", "dracula", "nord"]

    def __init__(
        self,
        theme: str = "dark",
        font_family: str = "Inter, sans-serif",
        font_size: int = 14,
        line_height: float = 1.5,
        auto_save: bool = True
    ):
        self.theme: str = theme if theme in self.VALID_THEMES else "dark"
        self.font_family: str = font_family
        self.font_size: int = font_size
        self.line_height: float = line_height
        self.auto_save: bool = auto_save

    def get_theme(self) -> str:
        """Returns current theme name."""
        return self.theme

    def set_theme(self, theme_name: str) -> bool:
        """Sets active IDE theme."""
        if theme_name in self.VALID_THEMES:
            self.theme = theme_name
            return True
        return False

    def get_font_family(self) -> str:
        """Returns font family string."""
        return self.font_family

    def get_font_size(self) -> int:
        """Returns font size in points."""
        return self.font_size

    def is_auto_save_enabled(self) -> bool:
        """Returns auto save status."""
        return self.auto_save

    def to_dict(self) -> Dict[str, Any]:
        """Serializes preferences to dictionary."""
        return {
            "theme": self.theme,
            "font_family": self.font_family,
            "font_size": self.font_size,
            "line_height": self.line_height,
            "auto_save": self.auto_save
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserPreferences":
        """Instantiates UserPreferences from dictionary."""
        return cls(
            theme=data.get("theme", "dark"),
            font_family=data.get("font_family", "Inter, sans-serif"),
            font_size=data.get("font_size", 14),
            line_height=data.get("line_height", 1.5),
            auto_save=data.get("auto_save", True)
        )
