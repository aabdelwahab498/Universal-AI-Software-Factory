"""
Static Path & Expression Resolver (v1.0.0)
Resolves static route concatenations and template literals into canonical path templates (e.g. /api/v1/users/{id}).
"""

from __future__ import annotations
import re
from typing import Tuple


class StaticResolver:
    """
    Resolves static path expressions and template literals without dynamic guessing.
    """

    @staticmethod
    def resolve_path(expr: str) -> Tuple[str, bool]:
        """
        Resolves an expression into a path template and an is_explicit boolean flag.
        
        Returns:
            (resolved_path, is_explicit)
        """
        if not expr or not isinstance(expr, str):
            return ("UNKNOWN", False)

        clean = expr.strip("'\"` ")

        # 1. Template literal parameter interpolation: `/api/users/${id}` -> `/api/users/{id}`
        if "${" in clean:
            resolved = re.sub(r"\$\{\s*([a-zA-Z0-9_\.]+)\s*\}", r"{\1}", clean)
            return (resolved, True)

        # 2. Dart interpolation: `/api/users/$id` -> `/api/users/{id}`
        if "$" in clean and not clean.startswith("$"):
            resolved = re.sub(r"\$([a-zA-Z0-9_]+)", r"{\1}", clean)
            return (resolved, True)

        # 3. Static concatenation: `"/api" + "/users"` -> `/api/users`
        if "+" in clean:
            parts = [p.strip("'\"` ") for p in clean.split("+")]
            if all(not p.startswith("process.env") and not p.startswith("buildUrl") for p in parts):
                resolved = "".join(parts).replace("//", "/")
                return (resolved, True)

        # 4. Standard literal route: `/api/v1/users`
        if clean.startswith("/"):
            return (clean, True)

        # 5. Dynamic function call or unresolvable expression: `buildUrl("users")`
        if "(" in clean or ")" in clean:
            return ("UNKNOWN", False)

        return (clean, True)
