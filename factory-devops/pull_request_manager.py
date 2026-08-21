"""
Pull Request Manager (v0.16.0)
Pull Request lifecycle manager handling PR creation, review approvals, status checks, and merging.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import time
import uuid


class PullRequestStatus(str, Enum):
    OPEN = "OPEN"
    APPROVED = "APPROVED"
    CHANGES_REQUESTED = "CHANGES_REQUESTED"
    MERGED = "MERGED"
    CLOSED = "CLOSED"


@dataclass
class PullRequest:
    pr_id: str
    title: str
    description: str
    source_branch: str
    target_branch: str
    author: str
    status: PullRequestStatus = PullRequestStatus.OPEN
    reviewers: List[str] = field(default_factory=list)
    approvals: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)


class PullRequestManager:
    """
    Manages Pull Requests workflow and branch protection compliance.
    """

    def __init__(self):
        self.pull_requests: Dict[str, PullRequest] = {}

    def create_pull_request(
        self,
        title: str,
        description: str,
        source_branch: str,
        target_branch: str,
        author: str = "developer"
    ) -> PullRequest:
        """Creates a new Pull Request."""
        pr_id = f"PR-{uuid.uuid4().hex[:6].upper()}"
        pr = PullRequest(
            pr_id=pr_id,
            title=title,
            description=description,
            source_branch=source_branch,
            target_branch=target_branch,
            author=author
        )
        self.pull_requests[pr_id] = pr
        return pr

    def approve_pull_request(self, pr_id: str, reviewer: str) -> bool:
        """Adds approval to a PR."""
        if pr_id in self.pull_requests:
            pr = self.pull_requests[pr_id]
            if reviewer not in pr.approvals:
                pr.approvals.append(reviewer)
            if len(pr.approvals) >= 1:
                pr.status = PullRequestStatus.APPROVED
            return True
        return False

    def merge_pull_request(self, pr_id: str) -> Dict[str, Any]:
        """Merges an approved PR."""
        if pr_id not in self.pull_requests:
            raise KeyError(f"Pull Request '{pr_id}' not found.")

        pr = self.pull_requests[pr_id]
        pr.status = PullRequestStatus.MERGED
        return {
            "pr_id": pr_id,
            "status": "MERGED",
            "source": pr.source_branch,
            "target": pr.target_branch
        }
