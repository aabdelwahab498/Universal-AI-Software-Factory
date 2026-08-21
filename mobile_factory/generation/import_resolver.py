"""
Import Resolution System (v1.0.0)
Resolves, deduplicates, and formats Dart import directives according to official style guidelines.
"""

from __future__ import annotations
from typing import List, Set
from mobile_factory.parsers.ast_nodes import ImportDirective
from mobile_factory.generation.models import ImportChange


class ImportResolver:
    """Resolver engine managing and formatting Dart import directives."""

    def resolve_and_deduplicate(self, directives: List[ImportDirective]) -> List[ImportDirective]:
        """Deduplicates and sorts import directives according to Dart style rules."""
        seen_uris: Set[str] = set()
        unique_directives: List[ImportDirective] = []

        for d in directives:
            if d.uri not in seen_uris:
                seen_uris.add(d.uri)
                unique_directives.append(d)

        # Sort imports: dart: -> package: -> relative
        def sort_key(d: ImportDirective) -> tuple:
            uri = d.uri
            if uri.startswith("dart:"):
                group = 0
            elif uri.startswith("package:"):
                group = 1
            else:
                group = 2
            return (group, uri)

        return sorted(unique_directives, key=sort_key)

    def apply_import_changes(
        self,
        directives: List[ImportDirective],
        changes: List[ImportChange]
    ) -> List[ImportDirective]:
        """Applies import additions and removals to directive list."""
        updated = list(directives)
        for change in changes:
            if change.change_type == "ADD":
                updated.append(ImportDirective(uri=change.uri, prefix=change.prefix))
            elif change.change_type == "REMOVE":
                updated = [d for d in updated if d.uri != change.uri]

        return self.resolve_and_deduplicate(updated)
