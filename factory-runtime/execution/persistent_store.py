# factory-runtime/execution/persistent_store.py
"""Persistent Store - SQLite & PostgreSQL-Ready Database Store for Projects, Executions & Artifacts."""

from __future__ import annotations
import os
import json
import sqlite3
import time
from typing import Dict, List, Any, Optional
from pathlib import Path


class PersistentExecutionStore:
    """PostgreSQL-ready SQLite database store managing projects, executions, agent runs, and artifacts."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        if not db_path:
            base_dir = Path(__file__).resolve().parent.parent.parent / "factory-engineering" / "data"
            base_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(base_dir / "production_runtime.db")

        self.db_path = db_path
        self._init_tables()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_tables(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    project_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    vision TEXT NOT NULL,
                    domain TEXT DEFAULT 'Enterprise SaaS',
                    status TEXT DEFAULT 'CREATED',
                    created_at REAL NOT NULL,
                    tenant_id TEXT DEFAULT 'TNT-DEFAULT'
                );
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS executions (
                    execution_id TEXT PRIMARY KEY,
                    project_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    logs TEXT DEFAULT '[]',
                    error_message TEXT,
                    started_at REAL NOT NULL,
                    completed_at REAL,
                    tenant_id TEXT DEFAULT 'TNT-DEFAULT',
                    FOREIGN KEY(project_id) REFERENCES projects(project_id)
                );
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agent_runs (
                    run_id TEXT PRIMARY KEY,
                    execution_id TEXT NOT NULL,
                    agent_name TEXT NOT NULL,
                    input_payload TEXT NOT NULL,
                    output_payload TEXT,
                    status TEXT NOT NULL,
                    latency_seconds REAL DEFAULT 0.0,
                    created_at REAL NOT NULL,
                    tenant_id TEXT DEFAULT 'TNT-DEFAULT',
                    FOREIGN KEY(execution_id) REFERENCES executions(execution_id)
                );
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS artifacts (
                    artifact_id TEXT PRIMARY KEY,
                    execution_id TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    content_type TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    tenant_id TEXT DEFAULT 'TNT-DEFAULT',
                    FOREIGN KEY(execution_id) REFERENCES executions(execution_id)
                );
            """)
            # Migration check for existing databases
            for table in ("projects", "executions", "agent_runs", "artifacts"):
                cursor.execute(f"PRAGMA table_info({table})")
                cols = [row["name"] for row in cursor.fetchall()]
                if "tenant_id" not in cols:
                    cursor.execute(f"ALTER TABLE {table} ADD COLUMN tenant_id TEXT DEFAULT 'TNT-DEFAULT'")
            conn.commit()

    def save_project(self, project_id: str, name: str, vision: str, domain: str = "Enterprise SaaS", tenant_id: str = "TNT-DEFAULT") -> Dict[str, Any]:
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        existing = self.get_project(project_id)
        if existing:
            existing_tid = existing.get("tenant_id", "TNT-DEFAULT")
            if existing_tid != tid:
                raise PermissionError(f"Cross-tenant modification denied: Project '{project_id}' belongs to tenant '{existing_tid}'")

        created_at = time.time()
        with self._get_connection() as conn:
            conn.cursor().execute(
                "INSERT OR REPLACE INTO projects (project_id, name, vision, domain, status, created_at, tenant_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (project_id, name, vision, domain, "CREATED", created_at, tid)
            )
            conn.commit()
        return {"project_id": project_id, "name": name, "vision": vision, "domain": domain, "status": "CREATED", "created_at": created_at, "tenant_id": tid}

    def get_project(self, project_id: str, tenant_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            row = conn.cursor().execute("SELECT * FROM projects WHERE project_id = ?", (project_id,)).fetchone()
            if row:
                d = dict(row)
                if tenant_id is not None and d.get("tenant_id") != tenant_id:
                    return None
                return d
        return None

    def update_project_status(self, project_id: str, status: str, tenant_id: Optional[str] = None) -> None:
        p = self.get_project(project_id)
        if p and tenant_id is not None and p.get("tenant_id") != tenant_id:
            raise PermissionError(f"Cross-tenant status update denied for project '{project_id}'.")

        with self._get_connection() as conn:
            conn.cursor().execute("UPDATE projects SET status = ? WHERE project_id = ?", (status, project_id))
            conn.commit()

    def create_execution(self, execution_id: str, project_id: str, tenant_id: str = "TNT-DEFAULT") -> Dict[str, Any]:
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        p = self.get_project(project_id)
        if p and p.get("tenant_id") != tid:
            raise PermissionError(f"Cross-tenant execution creation denied for project '{project_id}'.")

        started_at = time.time()
        with self._get_connection() as conn:
            conn.cursor().execute(
                "INSERT INTO executions (execution_id, project_id, status, logs, started_at, tenant_id) VALUES (?, ?, ?, ?, ?, ?)",
                (execution_id, project_id, "QUEUED", json.dumps([]), started_at, tid)
            )
            conn.commit()
        return {"execution_id": execution_id, "project_id": project_id, "status": "QUEUED", "started_at": started_at, "tenant_id": tid}

    def update_execution(self, execution_id: str, status: str, logs: Optional[List[str]] = None, error: Optional[str] = None, tenant_id: Optional[str] = None) -> None:
        e = self.get_execution(execution_id)
        if not e:
            raise KeyError(f"Execution '{execution_id}' not found.")
        if tenant_id is not None and e.get("tenant_id") != tenant_id:
            raise PermissionError(f"Cross-tenant execution update denied for execution '{execution_id}'.")

        with self._get_connection() as conn:
            completed_at = time.time() if status in ("COMPLETED", "FAILED", "CANCELLED") else None
            logs_str = json.dumps(logs or [])
            conn.cursor().execute(
                "UPDATE executions SET status = ?, logs = ?, error_message = ?, completed_at = ? WHERE execution_id = ?",
                (status, logs_str, error, completed_at, execution_id)
            )
            conn.commit()

    def get_execution(self, execution_id: str, tenant_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            row = conn.cursor().execute("SELECT * FROM executions WHERE execution_id = ?", (execution_id,)).fetchone()
            if row:
                d = dict(row)
                if tenant_id is not None and d.get("tenant_id") != tenant_id:
                    return None
                d["logs"] = json.loads(d["logs"]) if d["logs"] else []
                return d
        return None

    def delete_execution(self, execution_id: str, tenant_id: Optional[str] = None) -> bool:
        e = self.get_execution(execution_id)
        if not e:
            return False
        if tenant_id is not None and e.get("tenant_id") != tenant_id:
            raise PermissionError(f"Cross-tenant execution deletion denied for '{execution_id}'.")

        with self._get_connection() as conn:
            conn.cursor().execute("DELETE FROM executions WHERE execution_id = ?", (execution_id,))
            conn.commit()
        return True

    def list_projects(self, tenant_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            if tenant_id is not None:
                rows = conn.cursor().execute("SELECT * FROM projects WHERE tenant_id = ?", (tenant_id,)).fetchall()
            else:
                rows = conn.cursor().execute("SELECT * FROM projects").fetchall()
            return [dict(r) for r in rows]

    def list_agent_runs(self, project_id: Optional[str] = None, tenant_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            if tenant_id is not None:
                rows = conn.cursor().execute("SELECT * FROM agent_runs WHERE tenant_id = ?", (tenant_id,)).fetchall()
            else:
                rows = conn.cursor().execute("SELECT * FROM agent_runs").fetchall()
            res = []
            for r in rows:
                d = dict(r)
                d["input_payload"] = json.loads(d["input_payload"]) if d.get("input_payload") else {}
                d["output_payload"] = json.loads(d["output_payload"]) if d.get("output_payload") else {}
                res.append(d)
            return res

    def record_agent_run(self, run_id: str, execution_id: str, agent_name: str, input_payload: Dict[str, Any], output_payload: Optional[Dict[str, Any]], status: str, latency: float = 0.0, tenant_id: str = "TNT-DEFAULT") -> None:
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        with self._get_connection() as conn:
            conn.cursor().execute(
                "INSERT INTO agent_runs (run_id, execution_id, agent_name, input_payload, output_payload, status, latency_seconds, created_at, tenant_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (run_id, execution_id, agent_name, json.dumps(input_payload), json.dumps(output_payload or {}), status, latency, time.time(), tid)
            )
            conn.commit()

