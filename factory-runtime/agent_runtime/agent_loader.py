import asyncio
from pathlib import Path
from typing import Dict, Any, List, Optional
from .agent_registry import AgentRegistry, AgentMetadata

class AgentLoader:
    """
    Dynamic Hot-Reloading Agent Loader.
    Discovers, validates, registers, and health-checks workspace agents on-the-fly.
    """
    def __init__(self, registry: AgentRegistry, agents_dir: Optional[Path] = None):
        self.registry = registry
        self.agents_dir = agents_dir or registry.agents_dir

    def discover_and_load_all(self) -> List[AgentMetadata]:
        """Loads and registers all agent markdown definitions from agents_dir."""
        return self.registry.discover_agents()

    def hot_reload(self) -> Dict[str, Any]:
        """
        Hot-reloads workspace agents without restarting the runtime engine.
        Returns summary of added, updated, or removed agents.
        """
        existing_ids = set(m.id for m in self.registry.list_all_agents())
        fresh = self.registry.discover_agents()
        fresh_ids = set(m.id for m in fresh)

        added = list(fresh_ids - existing_ids)
        reloaded = list(fresh_ids.intersection(existing_ids))

        return {
            "status": "SUCCESS",
            "total_agents": len(fresh),
            "added_count": len(added),
            "reloaded_count": len(reloaded),
            "added_agents": added,
            "reloaded_agents": reloaded
        }

    async def run_health_checks(self) -> Dict[str, Any]:
        """
        Executes health check contract across all registered agent instances.
        """
        results = {}
        for meta in self.registry.list_all_agents():
            inst = self.registry.get_agent_instance(meta.id)
            if inst:
                try:
                    h_res = await inst.health()
                    meta.health = h_res.get("status", "HEALTHY")
                    results[meta.id] = h_res
                except Exception as e:
                    meta.health = "UNHEALTHY"
                    results[meta.id] = {"status": "UNHEALTHY", "error": str(e)}
            else:
                meta.health = "UNHEALTHY"
                results[meta.id] = {"status": "UNHEALTHY", "error": "Instance missing"}

        return results
