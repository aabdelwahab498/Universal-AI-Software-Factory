from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .agent_optimizer import AgentOptimizer, AgentVersion
from .workflow_optimizer import WorkflowOptimizer, WorkflowOptimizationPlan
from .prompt_optimizer import PromptOptimizer, PromptVersion

@dataclass
class MasterOptimizationPlan:
    plan_id: str
    target_component: str
    agent_updates: List[AgentVersion] = field(default_factory=list)
    workflow_updates: List[WorkflowOptimizationPlan] = field(default_factory=list)
    prompt_updates: List[PromptVersion] = field(default_factory=list)

class OptimizationEngine:
    """
    Orchestrates multi-tier optimizations across Agents, Workflows, and System Prompts.
    """
    def __init__(self):
        self.agent_optimizer = AgentOptimizer()
        self.workflow_optimizer = WorkflowOptimizer()
        self.prompt_optimizer = PromptOptimizer()

    def generate_plan(self, plan_id: str, agent_id: str, current_instructions: str, workflow_steps: int) -> MasterOptimizationPlan:
        agent_up = self.agent_optimizer.evolve_agent(agent_id, "v1.0", current_instructions, 70.0, "Include detailed unit test requirements.")
        wf_up = self.workflow_optimizer.optimize_workflow("main_dag", workflow_steps)
        prompt_up = self.prompt_optimizer.optimize_prompt(f"p_{agent_id}", 1, current_instructions)

        return MasterOptimizationPlan(
            plan_id=plan_id,
            target_component=agent_id,
            agent_updates=[agent_up],
            workflow_updates=[wf_up],
            prompt_updates=[prompt_up]
        )
