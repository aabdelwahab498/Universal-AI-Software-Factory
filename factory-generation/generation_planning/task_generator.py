"""
Task Generator (v0.19.0)
Granular developer tasks generator splitting stories into backend, frontend, and DB tasks.
"""

from typing import Dict, Any, List, Optional


class TaskGenerator:
    """
    Generates implementation task specifications.
    """

    def generate_tasks(self, story_id: str) -> List[Dict[str, Any]]:
        """Generates granular implementation tasks for a story."""
        return [
            {"task_id": f"TSK-{story_id}-DB", "type": "DATABASE", "description": "Create users table migration script"},
            {"task_id": f"TSK-{story_id}-BE", "type": "BACKEND", "description": "Implement POST /auth/register endpoint"},
            {"task_id": f"TSK-{story_id}-FE", "type": "FRONTEND", "description": "Build Registration form UI component"}
        ]
