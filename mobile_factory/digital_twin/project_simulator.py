"""
Project Simulator (v1.0.0)
Simulates sprint execution, feature completion, task dependencies, team velocity,
AI agent collaboration, and bottleneck identification for a DigitalTwin.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.digital_twin.models import DigitalTwin, SimulationScenario, SimulationEvent, SimulationTimeline


class ProjectSimulator:
    """
    Simulates project management and execution dynamics across sprints.
    """

    def simulate_project(
        self,
        twin: DigitalTwin,
        scenario: SimulationScenario
    ) -> Dict[str, Any]:
        """
        Runs project execution simulation across sprints.
        """
        delivery_spec = twin.delivery_spec
        total_tasks = delivery_spec.get("total_tasks", 36)
        sprint_count = delivery_spec.get("sprint_count", 4)
        base_velocity = delivery_spec.get("velocity_tasks_per_sprint", 9)
        
        events: List[SimulationEvent] = []
        completed_tasks = 0
        sprint_details = []
        bottlenecks = []
        
        for sprint_idx in range(1, sprint_count + 1):
            # Calculate agent efficiency modifier
            agent_efficiency = 1.25  # AI collaboration boost
            actual_velocity = int(base_velocity * agent_efficiency)
            
            # Check for simulated bottlenecks (e.g. dependency block in sprint 2 or 3)
            if sprint_idx == 2 and scenario.target_concurrent_users > 50000:
                actual_velocity = max(1, actual_velocity - 3)
                bottlenecks.append(f"Sprint {sprint_idx}: Database Schema Migration Lock Contention")
                events.append(SimulationEvent(
                    event_id=f"evt_sprint_{sprint_idx}_btl",
                    event_type="PROJECT_BOTTLENECK",
                    step=sprint_idx * 10,
                    source_component="ProjectSimulator",
                    description=f"Bottleneck detected in Sprint {sprint_idx}: Schema migration dependency.",
                    severity="WARNING"
                ))
            
            completed_tasks += actual_velocity
            completed_tasks = min(completed_tasks, total_tasks)
            
            sprint_details.append({
                "sprint": sprint_idx,
                "tasks_planned": base_velocity,
                "tasks_completed": actual_velocity,
                "cumulative_completed": completed_tasks,
                "sprint_health": "ON_TRACK" if actual_velocity >= base_velocity else "BEHIND"
            })
            
            events.append(SimulationEvent(
                event_id=f"evt_sprint_{sprint_idx}_comp",
                event_type="SPRINT_COMPLETED",
                step=sprint_idx * 10,
                source_component="ProjectSimulator",
                description=f"Sprint {sprint_idx} finished. {completed_tasks}/{total_tasks} tasks completed.",
                severity="INFO"
            ))

        completion_pct = round((completed_tasks / total_tasks) * 100, 2)
        total_weeks = delivery_spec.get("estimated_weeks", 8.0)
        actual_weeks = round(total_weeks * (1.0 + (0.1 if bottlenecks else 0.0)), 1)
        
        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "completion_percentage": completion_pct,
            "planned_weeks": total_weeks,
            "simulated_weeks": actual_weeks,
            "sprint_details": sprint_details,
            "bottlenecks": bottlenecks,
            "events": events
        }
