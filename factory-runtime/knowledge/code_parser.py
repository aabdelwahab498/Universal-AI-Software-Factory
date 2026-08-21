import re
import ast
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class CodeSymbol:
    name: str
    symbol_type: str  # class, interface, function, method, route, table, service, etc.
    file_path: str
    start_line: int
    end_line: int
    docstring: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ParsedCodeFile:
    file_path: str
    language: str
    imports: List[str] = field(default_factory=list)
    symbols: List[CodeSymbol] = field(default_factory=list)
    relationships: List[Dict[str, Any]] = field(default_factory=list)

class CodeParser:
    """
    AST and regex code parser extracting structural symbols and dependencies across languages.
    """
    def parse_code(self, file_path: Path) -> ParsedCodeFile:
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        raw_content = file_path.read_text(encoding="utf-8", errors="ignore")
        ext = file_path.suffix.lower()
        lang_map = {".py": "python", ".ts": "typescript", ".js": "javascript", ".cs": "csharp", ".java": "java", ".sql": "sql"}
        language = lang_map.get(ext, "generic")

        symbols = []
        imports = []
        relationships = []

        if language == "python":
            try:
                tree = ast.parse(raw_content)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            imports.append(alias.name)
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            imports.append(node.module)

                    elif isinstance(node, ast.ClassDef):
                        bases = [b.id for b in node.bases if isinstance(b, ast.Name)]
                        symbols.append(CodeSymbol(
                            name=node.name,
                            symbol_type="class",
                            file_path=str(file_path),
                            start_line=node.lineno,
                            end_line=getattr(node, "end_lineno", node.lineno + 10),
                            docstring=ast.get_docstring(node),
                            metadata={"bases": bases}
                        ))
                        for b in bases:
                            relationships.append({"source": node.name, "target": b, "type": "inherits_from"})

                    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        symbols.append(CodeSymbol(
                            name=node.name,
                            symbol_type="function",
                            file_path=str(file_path),
                            start_line=node.lineno,
                            end_line=getattr(node, "end_lineno", node.lineno + 5),
                            docstring=ast.get_docstring(node)
                        ))
            except Exception:
                # Fallback to regex parser if AST parse fails
                pass

        if not symbols:
            # Fallback regex symbol extraction
            class_matches = re.finditer(r"(?:class|interface|struct)\s+([A-Za-z0-9_]+)", raw_content)
            for m in class_matches:
                symbols.append(CodeSymbol(
                    name=m.group(1),
                    symbol_type="class",
                    file_path=str(file_path),
                    start_line=raw_content[:m.start()].count("\n") + 1,
                    end_line=raw_content[:m.start()].count("\n") + 20
                ))

            func_matches = re.finditer(r"(?:def|function|async function|fn)\s+([A-Za-z0-9_]+)", raw_content)
            for m in func_matches:
                symbols.append(CodeSymbol(
                    name=m.group(1),
                    symbol_type="function",
                    file_path=str(file_path),
                    start_line=raw_content[:m.start()].count("\n") + 1,
                    end_line=raw_content[:m.start()].count("\n") + 10
                ))

        return ParsedCodeFile(
            file_path=str(file_path),
            language=language,
            imports=list(set(imports)),
            symbols=symbols,
            relationships=relationships
        )
