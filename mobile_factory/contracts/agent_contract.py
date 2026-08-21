"""
IMobileAgent Abstract Contract (v1.0.0)
Defines the public interface for specialized AI agents operating within the Mobile Factory pipeline.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, Any
from mobile_factory.core.context import ExecutionContext


class IMobileAgent(ABC):
    """
    Interface: IMobileAgent

    Purpose:
        Defines the execution lifecycle for specialized AI subagents in the Mobile Factory pipeline
        (Analyzer Agent, Architect Agent, Generator Agent, Quality Agent, Security Agent).

    Responsibilities:
        - Receive prompt instructions, context parameters, and project metadata.
        - Execute domain-specific reasoning and step-by-step agent tasks.
        - Emit structured execution responses and record session diagnostics.

    Expected Inputs:
        - task_input: Dict containing task parameters, specs, and prompt inputs.
        - context: Active ExecutionContext tracking session state.

    Expected Outputs:
        - Dict[str, Any] agent execution result containing outputs, generated text, or decisions.

    Dependencies:
        - mobile_factory.core.context.ExecutionContext

    Extension Points:
        - Specialized agent plugins for multi-agent reasoning, design system interpretation, or code repair.
    """

    @property
    @abstractmethod
    def agent_id(self) -> str:
        """Returns the unique string identifier of the AI agent."""
        pass

    @property
    @abstractmethod
    def role_description(self) -> str:
        """Returns a human-readable summary of the agent's role and capabilities."""
        pass

    @abstractmethod
    def execute_task(
        self,
        task_input: Dict[str, Any],
        context: ExecutionContext
    ) -> Dict[str, Any]:
        """
        Executes an autonomous agent task within the Mobile Factory pipeline.

        Args:
            task_input: Task parameters and prompt input dict.
            context: Session execution context.

        Returns:
            Dict containing agent decisions, outputs, or generated artifacts.
        """
        pass
