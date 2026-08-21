"""
Relationship Generator (v0.19.0)
Generates foreign key constraints and table relationship mappings.
"""

from typing import Dict, Any, List, Optional


class RelationshipGenerator:
    """
    Generates foreign key constraint statements.
    """

    def generate_foreign_key(self, source_table: str, target_table: str, fk_col: str) -> str:
        """Generates foreign key SQL string."""
        return f"ALTER TABLE {source_table} ADD CONSTRAINT fk_{source_table}_{target_table} FOREIGN KEY ({fk_col}) REFERENCES {target_table}(id);\n"
