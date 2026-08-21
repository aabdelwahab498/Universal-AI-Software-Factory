import json
import datetime
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, List

from core.context import RuntimeContext
from models.execution import ExecutionStatus, Task, ExecutionPlan

class RuntimeMemory:
    def __init__(self, storage_dir: Optional[Path] = None):
        if storage_dir is None:
            root_dir = Path(__file__).resolve().parent.parent.parent
            storage_dir = root_dir / ".factory_memory"
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self._active_states: Dict[str, Dict[str, Any]] = {}

    def store_execution_state(self, context: RuntimeContext, extra_data: Optional[Dict[str, Any]] = None) -> None:
        state_data = {
            "context": context.to_dict(),
            "extra": extra_data or {},
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
        self._active_states[context.execution_id] = state_data

    def restore_execution_state(self, execution_id: str) -> Optional[Dict[str, Any]]:
        return self._active_states.get(execution_id)

    def clear_execution_state(self, execution_id: str) -> bool:
        if execution_id in self._active_states:
            del self._active_states[execution_id]
            return True
        return False


class CheckpointManager:
    def __init__(self, checkpoint_file: Optional[Path] = None):
        if checkpoint_file is None:
            root_dir = Path(__file__).resolve().parent.parent.parent
            checkpoint_file = root_dir / ".factory_state.json"
        self.checkpoint_file = Path(checkpoint_file)
        self.backup_dir = self.checkpoint_file.parent / ".factory_checkpoints_backup"

    def save(self, context: RuntimeContext, plan: Optional[ExecutionPlan] = None, tasks: Optional[List[Task]] = None) -> Path:
        self.checkpoint_file.parent.mkdir(parents=True, exist_ok=True)
        
        checkpoint_data = {
            "version": "0.2.0",
            "saved_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "context": context.to_dict(),
            "plan": plan.to_dict() if plan else None,
            "tasks": [t.to_dict() for t in tasks] if tasks else []
        }

        # Backup prior checkpoint if exists
        if self.checkpoint_file.exists():
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            backup_file = self.backup_dir / f"checkpoint_{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d_%H%M%S_%f')}.json"
            shutil.copy2(self.checkpoint_file, backup_file)

        with open(self.checkpoint_file, "w", encoding="utf-8") as f:
            json.dump(checkpoint_data, f, indent=2)

        return self.checkpoint_file

    def restore(self) -> Optional[Dict[str, Any]]:
        if not self.checkpoint_file.exists():
            return None
        try:
            with open(self.checkpoint_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def resume(self) -> Optional[RuntimeContext]:
        data = self.restore()
        if not data or "context" not in data:
            return None
        return RuntimeContext.from_dict(data["context"])

    def rollback(self) -> Optional[Dict[str, Any]]:
        if not self.backup_dir.exists():
            return None
        
        backups = sorted(self.backup_dir.glob("checkpoint_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not backups:
            return None
        
        latest_backup = backups[0]
        shutil.copy2(latest_backup, self.checkpoint_file)
        latest_backup.unlink()  # Consume backup
        return self.restore()
