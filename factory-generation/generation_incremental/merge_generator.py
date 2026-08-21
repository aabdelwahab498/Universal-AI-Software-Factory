"""
Merge Generator (v0.19.0)
Smart code merge engine preserving user-written custom modifications during regeneration.
"""

from typing import Dict, Any, List, Optional


class MergeGenerator:
    """
    Merges newly generated code with existing user edits.
    """

    def merge_code(self, existing_code: str, new_generated_code: str) -> str:
        """3-way merge preserving custom user comment blocks."""
        if "# CUSTOM_USER_CODE_BEGIN" in existing_code:
            # Extract custom user code block
            parts = existing_code.split("# CUSTOM_USER_CODE_BEGIN")
            user_part = parts[1].split("# CUSTOM_USER_CODE_END")[0]
            return new_generated_code + f"\n# CUSTOM_USER_CODE_BEGIN{user_part}# CUSTOM_USER_CODE_END\n"
        return new_generated_code
