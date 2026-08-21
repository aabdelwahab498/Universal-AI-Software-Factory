import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class ExperimentRecord:
    experiment_id: str
    name: str
    status: str = "RUNNING"  # RUNNING, COMPLETED, ROLLED_BACK
    current_strategy: str = ""
    new_strategy: str = ""
    score_before: float = 0.0
    score_after: float = 0.0
    decision: str = "PENDING"  # KEEP, ROLLBACK, PENDING

class ExperimentManager:
    """
    Manages controlled A/B experiments comparing strategy performance and executes keep vs rollback decisions.
    """
    def __init__(self):
        self._experiments: Dict[str, ExperimentRecord] = {}

    def start_experiment(self, name: str, current_strategy: str, new_strategy: str, baseline_score: float) -> ExperimentRecord:
        exp_id = f"exp_{uuid.uuid4().hex[:8]}"
        rec = ExperimentRecord(
            experiment_id=exp_id,
            name=name,
            current_strategy=current_strategy,
            new_strategy=new_strategy,
            score_before=baseline_score
        )
        self._experiments[exp_id] = rec
        return rec

    def evaluate_experiment(self, experiment_id: str, new_score: float) -> ExperimentRecord:
        rec = self._experiments.get(experiment_id)
        if not rec:
            raise ValueError(f"Experiment '{experiment_id}' not found")

        rec.score_after = new_score
        if new_score >= rec.score_before:
            rec.decision = "KEEP"
            rec.status = "COMPLETED"
        else:
            rec.decision = "ROLLBACK"
            rec.status = "ROLLED_BACK"

        return rec
