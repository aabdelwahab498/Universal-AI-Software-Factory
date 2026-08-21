"""
Backward-compatibility bridge re-exporting BackendCodeGenerator from canonical factory_backend owner.
"""

from factory_backend.backend_generator import BackendCodeGenerator

__all__ = ["BackendCodeGenerator"]
