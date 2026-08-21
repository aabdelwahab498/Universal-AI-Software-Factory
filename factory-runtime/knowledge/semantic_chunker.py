from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .code_parser import ParsedCodeFile, CodeSymbol
from .document_parser import DocumentNode

@dataclass
class KnowledgeChunk:
    chunk_id: str
    file_path: str
    symbol_name: Optional[str]
    chunk_type: str  # class, function, section, paragraph, table, endpoint
    content: str
    start_line: int
    end_line: int
    metadata: Dict[str, Any] = field(default_factory=dict)

class SemanticChunker:
    """
    Intelligent Semantic Chunker that avoids fixed-size splitting and chunks by logical code/doc boundaries.
    """
    def chunk_document(self, doc_node: DocumentNode) -> List[KnowledgeChunk]:
        chunks = []
        lines = doc_node.content.splitlines()

        if doc_node.sections:
            for idx, sec in enumerate(doc_node.sections):
                heading = sec.get("heading", f"Section {idx+1}")
                content = sec.get("content", "")
                chunks.append(KnowledgeChunk(
                    chunk_id=f"{doc_node.file_path}#sec_{idx}",
                    file_path=doc_node.file_path,
                    symbol_name=heading,
                    chunk_type="section",
                    content=content,
                    start_line=1,
                    end_line=len(content.splitlines()),
                    metadata={"heading": heading, "doc_type": doc_node.doc_type}
                ))
        else:
            # Fallback paragraph chunking
            paragraphs = doc_node.content.split("\n\n")
            line_idx = 1
            for p_idx, p in enumerate(paragraphs):
                if p.strip():
                    p_lines = len(p.splitlines())
                    chunks.append(KnowledgeChunk(
                        chunk_id=f"{doc_node.file_path}#para_{p_idx}",
                        file_path=doc_node.file_path,
                        symbol_name=f"Paragraph {p_idx+1}",
                        chunk_type="paragraph",
                        content=p,
                        start_line=line_idx,
                        end_line=line_idx + p_lines,
                        metadata={"doc_type": doc_node.doc_type}
                    ))
                    line_idx += p_lines + 1

        return chunks

    def chunk_code(self, parsed_code: ParsedCodeFile, raw_content: str) -> List[KnowledgeChunk]:
        chunks = []
        lines = raw_content.splitlines()

        if parsed_code.symbols:
            for s_idx, sym in enumerate(parsed_code.symbols):
                start = max(0, sym.start_line - 1)
                end = min(len(lines), sym.end_line)
                symbol_content = "\n".join(lines[start:end])

                chunks.append(KnowledgeChunk(
                    chunk_id=f"{parsed_code.file_path}#{sym.symbol_type}_{sym.name}_{s_idx}",
                    file_path=parsed_code.file_path,
                    symbol_name=sym.name,
                    chunk_type=sym.symbol_type,
                    content=symbol_content,
                    start_line=sym.start_line,
                    end_line=sym.end_line,
                    metadata={
                        "language": parsed_code.language,
                        "docstring": sym.docstring,
                        "imports": parsed_code.imports
                    }
                ))
        else:
            # File-level chunk fallback if no symbols detected
            chunks.append(KnowledgeChunk(
                chunk_id=f"{parsed_code.file_path}#file",
                file_path=parsed_code.file_path,
                symbol_name=parsed_code.file_path,
                chunk_type="file",
                content=raw_content,
                start_line=1,
                end_line=len(lines),
                metadata={"language": parsed_code.language}
            ))

        return chunks
