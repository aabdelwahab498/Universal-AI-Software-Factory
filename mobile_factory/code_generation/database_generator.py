"""
Backward-compatibility bridge re-exporting DatabaseCodeGenerator from canonical factory_database owner.
"""

from factory_database.database_generator import DatabaseCodeGenerator

__all__ = ["DatabaseCodeGenerator"]
