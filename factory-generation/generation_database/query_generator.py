"""
Query Generator (v0.19.0)
Generates optimized SQL queries and data access helper methods.
"""

from typing import Dict, Any, List, Optional


class QueryGenerator:
    """
    Generates SQL data query helper functions.
    """

    def generate_select_query(self, table_name: str = "users") -> str:
        """Generates SELECT query template string."""
        return f"SELECT id, name, email FROM {table_name} WHERE active = true ORDER BY created_at DESC;"
