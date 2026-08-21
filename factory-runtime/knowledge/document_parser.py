import re
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class DocumentNode:
    file_path: str
    doc_type: str
    title: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    sections: List[Dict[str, Any]] = field(default_factory=list)

class DocumentParser:
    """
    Parses unstructured & semi-structured documents, specs, config files, and code text into structured DocumentNodes.
    """
    SUPPORTED_EXTENSIONS = {
        ".md": "markdown",
        ".txt": "text",
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".xml": "xml",
        ".html": "html",
        ".sql": "sql",
        ".py": "python",
        ".cs": "csharp",
        ".java": "java",
        ".ts": "typescript",
        ".js": "javascript",
        ".dart": "flutter",
        ".dockerfile": "dockerfile",
        "dockerfile": "dockerfile",
        ".log": "log"
    }

    def parse_file(self, file_path: Path) -> DocumentNode:
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        raw_content = file_path.read_text(encoding="utf-8", errors="ignore")
        ext = file_path.suffix.lower()
        if not ext and file_path.name.lower() == "dockerfile":
            ext = "dockerfile"

        doc_type = self.SUPPORTED_EXTENSIONS.get(ext, "text")
        title = file_path.stem.replace("_", " ").replace("-", " ").title()

        sections = []

        if doc_type == "markdown":
            # Extract markdown headings
            current_heading = "Overview"
            current_lines = []
            for line in raw_content.splitlines():
                if line.startswith("#"):
                    if current_lines:
                        sections.append({"heading": current_heading, "content": "\n".join(current_lines)})
                        current_lines = []
                    current_heading = line.lstrip("#").strip()
                else:
                    current_lines.append(line)
            if current_lines:
                sections.append({"heading": current_heading, "content": "\n".join(current_lines)})

        elif doc_type in ["json", "yaml"]:
            try:
                data = json.loads(raw_content) if doc_type == "json" else {}
                sections.append({"heading": "Structure", "keys": list(data.keys()) if isinstance(data, dict) else []})
            except Exception:
                pass

        return DocumentNode(
            file_path=str(file_path),
            doc_type=doc_type,
            title=title,
            content=raw_content,
            metadata={"size_bytes": len(raw_content), "line_count": len(raw_content.splitlines())},
            sections=sections
        )
