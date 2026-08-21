# engineering_core/project_manager.py
"""ProjectManager handles project lifecycle, state persistence, and transitions.

It uses a SQLite database (factory-engineering/data/engineering.db) for persistence and
stores a JSON backup in `factory-engineering/data/backups/projects_backup.json`.
"""

import json
import sqlite3
import uuid
from pathlib import Path
from enum import Enum, auto
from typing import Dict, Any, Optional

# Define possible lifecycle states
class ProjectState(Enum):
    IDEA = auto()
    DISCOVERY = auto()
    PLANNING = auto()
    ARCHITECTURE = auto()
    DEVELOPMENT = auto()
    TESTING = auto()
    SECURITY_REVIEW = auto()
    DEPLOYMENT_READY = auto()
    PRODUCTION = auto()
    EVOLUTION = auto()

    def __str__(self):
        return self.name


class ProjectRepository:
    """Abstract repository interface for persisting project metadata."""

    def save(self, project_id: str, data: Dict[str, Any]):
        raise NotImplementedError

    def load(self, project_id: str) -> Optional[Dict[str, Any]]:
        raise NotImplementedError

    def list_projects(self) -> Dict[str, Dict[str, Any]]:
        raise NotImplementedError

    def export_backup(self):
        raise NotImplementedError


class SQLiteProjectRepository(ProjectRepository):
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._ensure_db()

    def _ensure_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                project_id TEXT PRIMARY KEY,
                project_name TEXT NOT NULL,
                state TEXT NOT NULL,
                data TEXT NOT NULL
            )
            """
        )
        conn.commit()
        conn.close()

    def save(self, project_id: str, data: Dict[str, Any]):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        json_data = json.dumps(data)
        c.execute(
            "INSERT OR REPLACE INTO projects (project_id, project_name, state, data) VALUES (?, ?, ?, ?)",
            (project_id, data.get("project_name"), data.get("state"), json_data),
        )
        conn.commit()
        conn.close()

    def load(self, project_id: str) -> Optional[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT data FROM projects WHERE project_id = ?", (project_id,))
        row = c.fetchone()
        conn.close()
        if row:
            return json.loads(row[0])
        return None

    def list_projects(self) -> Dict[str, Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT project_id, data FROM projects")
        result = {}
        for pid, data in c.fetchall():
            result[pid] = json.loads(data)
        conn.close()
        return result

    def export_backup(self):
        backup_dir = self.db_path.parent / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup_file = backup_dir / "projects_backup.json"
        with backup_file.open("w", encoding="utf-8") as f:
            json.dump(self.list_projects(), f, indent=2)
        return backup_file


class ProjectManager:
    """High‑level manager that coordinates lifecycle and persistence.

    Used internally by EngineeringEngine; not part of the public API.
    """

    def __init__(self, repository: ProjectRepository | None = None):
        if repository is None:
            data_dir = Path(__file__).resolve().parents[2] / "data"
            data_dir.mkdir(parents=True, exist_ok=True)
            repository = SQLiteProjectRepository(data_dir / "engineering.db")
        self.repo = repository

    def create_project(self, project_name: str) -> str:
        project_id = str(uuid.uuid4())
        project_path = Path("projects") / project_name
        project_path.mkdir(parents=True, exist_ok=True)
        state = ProjectState.IDEA.name
        project_record = {
            "project_id": project_id,
            "project_name": project_name,
            "project_path": str(project_path),
            "state": state,
            "metadata": {},
        }
        self.repo.save(project_id, project_record)
        return project_id

    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        return self.repo.load(project_id)

    def update_state(self, project_id: str, new_state: ProjectState):
        project = self.repo.load(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")
        project["state"] = new_state.name
        self.repo.save(project_id, project)

    def get_state(self, project_id: str) -> Optional[ProjectState]:
        project = self.repo.load(project_id)
        if not project:
            return None
        return ProjectState[project["state"]]

    def list_projects(self) -> Dict[str, Dict[str, Any]]:
        return self.repo.list_projects()

    def export_backup(self) -> Path:
        return self.repo.export_backup()
