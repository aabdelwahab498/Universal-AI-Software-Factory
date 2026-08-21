from dataclasses import dataclass
from typing import Dict, Any, List, Optional
from models.workflow_graph import WorkflowNode
from .agent_registry import AgentRegistry, AgentMetadata

@dataclass
class MatchResult:
    agent_id: str
    metadata: AgentMetadata
    confidence_score: float
    reason: str
    is_fallback: bool = False

class CapabilityMatcher:
    def __init__(self, registry: AgentRegistry, fallback_agent_id: str = "factory-orchestrator-agent"):
        self.registry = registry
        self.fallback_agent_id = fallback_agent_id

    def match_agent(
        self,
        node: WorkflowNode,
        context: Optional[Dict[str, Any]] = None,
        required_capabilities: Optional[List[str]] = None
    ) -> MatchResult:
        """
        Finds the highest-confidence agent match for a given task node.
        Calculates score based on exact agent ID match, capability overlap, priority, and role fit.
        Falls back to default orchestrator if no candidate scores > 0.3.
        """
        context = context or {}
        req_caps = set(required_capabilities or node.capabilities or [node.agent])

        agents = self.registry.list_all_agents()
        if not agents:
            # Re-discover agents if registry is empty
            agents = self.registry.discover_agents()

        best_match: Optional[AgentMetadata] = None
        best_score: float = -1.0
        best_reason: str = "No candidates evaluated"

        for meta in agents:
            score, reason = self.calculate_confidence_score(meta, node, req_caps, context)
            if score > best_score:
                best_score = score
                best_match = meta
                best_reason = reason

        # Check if best match is satisfactory or fallback required
        if best_match and best_score >= 0.3:
            return MatchResult(
                agent_id=best_match.id,
                metadata=best_match,
                confidence_score=round(best_score, 2),
                reason=best_reason,
                is_fallback=False
            )

        # Fallback selection
        fallback_meta = self.registry.get_agent_metadata(self.fallback_agent_id)
        if not fallback_meta:
            fallback_meta = AgentMetadata(
                id=self.fallback_agent_id,
                name="Factory Orchestrator Agent (Fallback)",
                role="orchestrator",
                capabilities=["orchestration", "*"],
                health="HEALTHY"
            )

        return MatchResult(
            agent_id=self.fallback_agent_id,
            metadata=fallback_meta,
            confidence_score=0.5,
            reason=f"Fallback triggered. Top candidate score ({best_score:.2f}) below threshold.",
            is_fallback=True
        )

    def calculate_confidence_score(
        self,
        meta: AgentMetadata,
        node: WorkflowNode,
        req_caps: set,
        context: Dict[str, Any]
    ) -> tuple[float, str]:
        score = 0.0
        reasons = []

        # 1. Direct ID / Agent Name Match (Strongest signal: +0.6)
        if meta.id == node.agent or meta.name == node.agent:
            score += 0.6
            reasons.append("Direct ID match")

        # 2. Capability Overlap (+0.3 max)
        agent_caps = set(meta.capabilities)
        if req_caps:
            overlap = req_caps.intersection(agent_caps)
            if overlap:
                overlap_ratio = len(overlap) / max(len(req_caps), 1)
                cap_score = min(0.3, overlap_ratio * 0.3)
                score += cap_score
                reasons.append(f"Capabilities overlap: {list(overlap)}")

        # 3. Agent Priority Weight (+0.1 max)
        priority_weight = (meta.priority / 100.0) * 0.1
        score += priority_weight

        # 4. Availability & Health Penalty
        if meta.health != "HEALTHY":
            score -= 0.4
            reasons.append("Unhealthy status penalty")

        if meta.status in ["BUSY", "DISABLED", "FAILED"]:
            score -= 0.3
            reasons.append(f"Status penalty ({meta.status})")

        return min(1.0, max(0.0, score)), "; ".join(reasons) or "Base match score"
