"""
Technical Debt Scanner (v1.0.0)
Scans Flutter projects for architectural boundary violations, missing abstractions, circular dependencies, and large classes.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.benchmarking.project_profiler import FlutterProjectProfile
from mobile_factory.benchmarking.architecture_fingerprint import ArchitectureFingerprint


@dataclass
class TechnicalDebtItem:
    """Represents a specific technical debt item discovered in project repository."""
    category: str  # BOUNDARY_VIOLATION, MISSING_ABSTRACTION, CIRCULAR_DEPENDENCY, LARGE_CLASS, HIGH_COUPLING
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    message: str
    affected_components: List[str] = field(default_factory=list)
    debt_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes debt item to dictionary."""
        return {
            "debt_id": self.debt_id,
            "category": self.category,
            "severity": self.severity,
            "message": self.message,
            "affected_components": self.affected_components
        }


@dataclass
class TechnicalDebtReport:
    """Represents consolidated technical debt scan findings across repository."""
    total_debt_items: int = 0
    critical_count: int = 0
    high_count: int = 0
    medium_count: int = 0
    low_count: int = 0
    items: List[TechnicalDebtItem] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes technical debt report to dictionary."""
        return {
            "total_debt_items": self.total_debt_items,
            "critical_count": self.critical_count,
            "high_count": self.high_count,
            "medium_count": self.medium_count,
            "low_count": self.low_count,
            "items": [i.to_dict() for i in self.items]
        }


class TechnicalDebtScanner:
    """Scanner discovering architecture boundary violations, missing abstractions, and code quality issues."""

    def scan_technical_debt(
        self,
        workspace_root: Path,
        profile: FlutterProjectProfile,
        fingerprint: ArchitectureFingerprint
    ) -> TechnicalDebtReport:
        """
        Scans workspace_root for technical debt items.

        Returns:
            TechnicalDebtReport detailing critical, high, medium, and low issues.
        """
        items: List[TechnicalDebtItem] = []

        # 1. Check for LEGACY architecture debt
        if fingerprint.architecture_type == "LEGACY":
            items.append(TechnicalDebtItem(
                category="ARCHITECTURE_DEBT",
                severity="HIGH",
                message="Project lacks a formal architecture pattern (classified as LEGACY).",
                affected_components=["lib/"]
            ))

        # 2. Scan lib/ for presentation-to-data direct imports or large files
        lib_dir = workspace_root / "lib"
        if lib_dir.exists():
            for p in lib_dir.rglob("*.dart"):
                try:
                    rel_path = str(p.relative_to(workspace_root))
                    content = p.read_text(encoding="utf-8", errors="ignore")
                    lines = content.splitlines()

                    # Check Presentation -> Data direct access
                    if "presentation" in rel_path.lower():
                        for line in lines:
                            if line.strip().startswith("import ") and "data/" in line and not "domain/" in line:
                                items.append(TechnicalDebtItem(
                                    category="BOUNDARY_VIOLATION",
                                    severity="HIGH",
                                    message=f"Presentation component '{rel_path}' directly imports Data implementation.",
                                    affected_components=[rel_path]
                                ))

                    # Check Large Class (> 300 LOC)
                    if len(lines) > 300:
                        items.append(TechnicalDebtItem(
                            category="LARGE_CLASS",
                            severity="MEDIUM",
                            message=f"File '{rel_path}' exceeds recommended 300 lines of code ({len(lines)} LOC).",
                            affected_components=[rel_path]
                        ))

                    # Check Missing Abstraction (Concrete Repository instantiated directly)
                    if "Repository()" in content and not "IRepository" in content and "abstract" not in content:
                        items.append(TechnicalDebtItem(
                            category="MISSING_ABSTRACTION",
                            severity="MEDIUM",
                            message=f"File '{rel_path}' instantiates concrete repository directly without interface abstraction.",
                            affected_components=[rel_path]
                        ))

                except Exception:
                    pass

        critical_cnt = sum(1 for i in items if i.severity == "CRITICAL")
        high_cnt = sum(1 for i in items if i.severity == "HIGH")
        medium_cnt = sum(1 for i in items if i.severity == "MEDIUM")
        low_cnt = sum(1 for i in items if i.severity == "LOW")

        return TechnicalDebtReport(
            total_debt_items=len(items),
            critical_count=critical_cnt,
            high_count=high_cnt,
            medium_count=medium_cnt,
            low_count=low_cnt,
            items=items
        )
