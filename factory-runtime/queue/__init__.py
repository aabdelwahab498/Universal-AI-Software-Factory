"""
Execution Queue Package for Factory Runtime Engine.
"""
import os
import sys
import importlib.util

from .execution_queue import QueueItem, ExecutionQueue

# Re-export stdlib queue symbols to handle stdlib shadowing when factory-runtime is in sys.path
try:
    _stdlib_path = os.path.join(sys.base_prefix, "Lib", "queue.py")
    if os.path.exists(_stdlib_path):
        _spec = importlib.util.spec_from_file_location("_stdlib_queue", _stdlib_path)
        if _spec and _spec.loader:
            _mod = importlib.util.module_from_spec(_spec)
            _spec.loader.exec_module(_mod)
            Queue = getattr(_mod, "Queue", None)
            LifoQueue = getattr(_mod, "LifoQueue", None)
            PriorityQueue = getattr(_mod, "PriorityQueue", None)
            Empty = getattr(_mod, "Empty", None)
            Full = getattr(_mod, "Full", None)
except Exception:
    pass

__all__ = ["QueueItem", "ExecutionQueue"]

