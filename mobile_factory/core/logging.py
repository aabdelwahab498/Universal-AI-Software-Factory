"""
Mobile Factory Logging Infrastructure (v1.0.0)
Defines abstract logging contracts and thread-safe logger implementations for diagnostic output.
"""

from __future__ import annotations
import logging
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any


class ILogger(ABC):
    """Abstract interface defining the infrastructure logging contract."""

    @abstractmethod
    def debug(self, message: str, **kwargs: Any) -> None:
        """Logs a debug-level diagnostic message."""
        pass

    @abstractmethod
    def info(self, message: str, **kwargs: Any) -> None:
        """Logs an informational diagnostic message."""
        pass

    @abstractmethod
    def warning(self, message: str, **kwargs: Any) -> None:
        """Logs a warning diagnostic message."""
        pass

    @abstractmethod
    def error(self, message: str, **kwargs: Any) -> None:
        """Logs an error diagnostic message."""
        pass


class ConsoleLogger(ILogger):
    """Production console and standard stream logger implementation."""

    def __init__(self, name: str = "MobileFactory", level: str = "INFO") -> None:
        self._logger = logging.getLogger(name)
        numeric_level = getattr(logging, level.upper(), logging.INFO)
        self._logger.setLevel(numeric_level)
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s")
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)

    def debug(self, message: str, **kwargs: Any) -> None:
        self._logger.debug(message)

    def info(self, message: str, **kwargs: Any) -> None:
        self._logger.info(message)

    def warning(self, message: str, **kwargs: Any) -> None:
        self._logger.warning(message)

    def error(self, message: str, **kwargs: Any) -> None:
        self._logger.error(message)


class NullLogger(ILogger):
    """No-op logger implementation for silent or testing execution modes."""

    def debug(self, message: str, **kwargs: Any) -> None:
        pass

    def info(self, message: str, **kwargs: Any) -> None:
        pass

    def warning(self, message: str, **kwargs: Any) -> None:
        pass

    def error(self, message: str, **kwargs: Any) -> None:
        pass
