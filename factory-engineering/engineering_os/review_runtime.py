# factory-engineering/engineering_os/review_runtime.py
"""Multi-Level Review Runtime - Quality gates, peer, senior, security, performance & release reviews."""

from __future__ import annotations
import uuid
import time
from enum import Enum
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


class ReviewStage(Enum):
    PEER = "PEER"
    SENIOR = "SENIOR"
    ARCHITECT = "ARCHITECT"
    SECURITY = "SECURITY"
    PERFORMANCE = "PERFORMANCE"
    COMPLIANCE = "COMPLIANCE"
    QA = "QA"
    RELEASE = "RELEASE"


@dataclass
class ReviewTask:
    review_id: str
    artifact_id: str
    stage: ReviewStage
    status: str = "PENDING"  # PENDING, APPROVED, REJECTED
    reviewer_id: Optional[str] = None
    comments: str = ""
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class MultiLevelReviewRuntime:
    """Manages multi-stage engineering review pipelines."""

    REQUIRED_STAGES = [
        ReviewStage.PEER,
        ReviewStage.SENIOR,
        ReviewStage.SECURITY,
        ReviewStage.QA,
        ReviewStage.RELEASE
    ]

    def __init__(self) -> None:
        self._reviews: Dict[str, List[ReviewTask]] = {}

    def initiate_review_pipeline(self, artifact_id: str, stages: Optional[List[ReviewStage]] = None) -> List[ReviewTask]:
        pipeline_stages = stages or self.REQUIRED_STAGES
        tasks: List[ReviewTask] = []
        for stage in pipeline_stages:
            review_id = f"rev-{uuid.uuid4().hex[:8]}"
            task = ReviewTask(review_id=review_id, artifact_id=artifact_id, stage=stage)
            tasks.append(task)
        self._reviews[artifact_id] = tasks
        return tasks

    def submit_review(self, artifact_id: str, stage: ReviewStage, reviewer_id: str, approved: bool, comments: str = "") -> bool:
        tasks = self._reviews.get(artifact_id, [])
        for task in tasks:
            if task.stage == stage:
                task.reviewer_id = reviewer_id
                task.status = "APPROVED" if approved else "REJECTED"
                task.comments = comments
                task.updated_at = time.time()
                return True
        return False

    def is_approved_for_release(self, artifact_id: str) -> bool:
        tasks = self._reviews.get(artifact_id, [])
        if not tasks:
            return False
        return all(t.status == "APPROVED" for t in tasks)

    def get_review_status(self, artifact_id: str) -> Dict[str, Any]:
        tasks = self._reviews.get(artifact_id, [])
        return {
            "artifact_id": artifact_id,
            "total_stages": len(tasks),
            "approved_stages": len([t for t in tasks if t.status == "APPROVED"]),
            "is_release_ready": self.is_approved_for_release(artifact_id),
            "stages": [
                {
                    "stage": t.stage.value,
                    "status": t.status,
                    "reviewer": t.reviewer_id,
                    "comments": t.comments
                } for t in tasks
            ]
        }
