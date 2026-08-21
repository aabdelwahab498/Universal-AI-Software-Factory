"""
Branch Manager (v0.16.0)
Branch lifecycle manager and branch protection rules evaluator.
"""

from typing import Dict, Any, List, Optional, Set


class BranchManager:
    """
    Manages git branches and branch protection policy enforcement.
    """

    def __init__(self, default_branch: str = "main"):
        self.active_branch: str = default_branch
        self.branches: Set[str] = {default_branch, "develop"}
        self.protection_rules: Dict[str, Dict[str, Any]] = {
            "main": {
                "require_pull_request": True,
                "required_approvals": 2,
                "require_code_review": True,
                "require_status_checks": True
            },
            "production": {
                "require_pull_request": True,
                "required_approvals": 2,
                "require_code_review": True,
                "require_status_checks": True
            }
        }

    def create_branch(self, branch_name: str, checkout: bool = True) -> Dict[str, Any]:
        """Creates a new branch and optionally checks it out."""
        self.branches.add(branch_name)
        if checkout:
            self.active_branch = branch_name
        return {"branch": branch_name, "active": self.active_branch == branch_name}

    def checkout(self, branch_name: str) -> bool:
        """Switches active branch."""
        if branch_name in self.branches:
            self.active_branch = branch_name
            return True
        return False

    def is_protected(self, branch_name: str) -> bool:
        """Checks if a branch has protection rules enabled."""
        return branch_name in self.protection_rules

    def get_protection_rule(self, branch_name: str) -> Optional[Dict[str, Any]]:
        """Returns protection rule configuration for a branch."""
        return self.protection_rules.get(branch_name)
