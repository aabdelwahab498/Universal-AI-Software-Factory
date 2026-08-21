from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .retrieval_engine import KnowledgeItem

@dataclass
class BuiltContext:
    prompt_context: str
    included_items: List[KnowledgeItem]
    total_tokens_estimated: int
    truncated: bool

class ContextBuilder:
    """
    Optimizes LLM context construction under strict token budget constraints.
    Deduplicates, ranks by relevance, and formats context templates cleanly.
    """
    def __init__(self, default_token_budget: int = 4096):
        self.default_token_budget = default_token_budget

    def _estimate_tokens(self, text: str) -> int:
        # Approximate 1 token ~= 4 chars / 0.75 words
        return max(1, len(text) // 4)

    def build_context(
        self,
        knowledge_items: List[KnowledgeItem],
        token_budget: Optional[int] = None,
        system_instructions: str = "Relevant Codebase Context:"
    ) -> BuiltContext:
        budget = token_budget if token_budget is not None else self.default_token_budget
        used_tokens = self._estimate_tokens(system_instructions)

        included = []
        seen_contents = set()
        formatted_blocks = []
        truncated = False

        # Rank items by score
        sorted_items = sorted(knowledge_items, key=lambda x: x.score, reverse=True)

        for item in sorted_items:
            # Deduplication
            content_hash = hash(item.content.strip())
            if content_hash in seen_contents:
                continue
            seen_contents.add(content_hash)

            header = f"\n--- File: {item.file_path} (Symbol: {item.symbol_name or 'N/A'}, Score: {item.score:.2f}) ---"
            block_text = f"{header}\n{item.content}\n"
            block_tokens = self._estimate_tokens(block_text)

            if used_tokens + block_tokens <= budget:
                formatted_blocks.append(block_text)
                included.append(item)
                used_tokens += block_tokens
            else:
                truncated = True
                break

        full_prompt = f"{system_instructions}\n" + "".join(formatted_blocks)

        return BuiltContext(
            prompt_context=full_prompt,
            included_items=included,
            total_tokens_estimated=used_tokens,
            truncated=truncated
        )
