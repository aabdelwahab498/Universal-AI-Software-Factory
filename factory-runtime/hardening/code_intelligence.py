# factory-runtime/hardening/code_intelligence.py
"""Code Intelligence Engine - AST Symbol Discovery & Impact Analysis before Code Edits."""

from __future__ import annotations
import ast
import os
from typing import Dict, List, Any, Optional, Set
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class CodeSymbol:
    name: str
    symbol_type: str  # FUNCTION, CLASS, IMPORT, VARIABLE
    line_number: int
    docstring: Optional[str] = None


@dataclass
class ImpactAnalysisReport:
    target_symbol: str
    target_file: str
    dependent_files: List[str]
    potential_breaking_changes: List[str]
    risk_level: str  # HIGH, MEDIUM, LOW

    def to_dict(self) -> Dict[str, Any]:
        return {
            "target_symbol": self.target_symbol,
            "target_file": self.target_file,
            "dependent_files": self.dependent_files,
            "potential_breaking_changes": self.potential_breaking_changes,
            "risk_level": self.risk_level
        }


class CodeIntelligenceEngine:
    """Discovers AST symbols, maps import graphs, and evaluates potential breaking risks before code modification."""

    def __init__(self, workspace_root: str) -> None:
        self.workspace_root = Path(workspace_root).resolve()

    def discover_symbols(self, file_content: str) -> List[CodeSymbol]:
        symbols: List[CodeSymbol] = []
        try:
            tree = ast.parse(file_content)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    doc = ast.get_docstring(node)
                    symbols.append(CodeSymbol(name=node.name, symbol_type="FUNCTION", line_number=node.lineno, docstring=doc))
                elif isinstance(node, ast.ClassDef):
                    doc = ast.get_docstring(node)
                    symbols.append(CodeSymbol(name=node.name, symbol_type="CLASS", line_number=node.lineno, docstring=doc))
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        symbols.append(CodeSymbol(name=alias.name, symbol_type="IMPORT", line_number=node.lineno))
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ""
                    for alias in node.names:
                        symbols.append(CodeSymbol(name=f"{mod}.{alias.name}", symbol_type="IMPORT", line_number=node.lineno))
        except Exception:
            pass
        return symbols

    def analyze_modification_impact(self, target_file: str, symbol_name: str) -> ImpactAnalysisReport:
        dependent_files: List[str] = []
        breaking_risks: List[str] = []

        target_base = Path(target_file).stem

        for py_file in self.workspace_root.glob("**/*.py"):
            rel_path = str(py_file.relative_to(self.workspace_root)).replace("\\", "/")
            if rel_path == target_file:
                continue

            try:
                text = py_file.read_text(encoding="utf-8")
                if symbol_name in text or target_base in text:
                    dependent_files.append(rel_path)
            except Exception:
                pass

        if len(dependent_files) > 3:
            risk = "HIGH"
            breaking_risks.append(f"Symbol '{symbol_name}' is referenced across {len(dependent_files)} external files.")
        elif len(dependent_files) > 0:
            risk = "MEDIUM"
            breaking_risks.append(f"Symbol '{symbol_name}' is referenced in {len(dependent_files)} external file(s).")
        else:
            risk = "LOW"
            breaking_risks.append(f"Symbol '{symbol_name}' has no detected external file dependencies.")

        return ImpactAnalysisReport(
            target_symbol=symbol_name,
            target_file=target_file,
            dependent_files=dependent_files,
            potential_breaking_changes=breaking_risks,
            risk_level=risk
        )
