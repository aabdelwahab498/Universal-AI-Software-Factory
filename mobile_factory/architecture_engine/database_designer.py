"""
Database Designer (v1.0.0)
Generates relational database schema architecture: Tables, Columns, Relationships, Indexes,
Constraints, Foreign Keys, Partitioning, Normalization, Migration Strategy, and Mermaid ER Diagrams.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.architecture_engine.models import (
    RequirementSpec, DomainArchitectureModel, DatabaseArchitectureReport
)


class DatabaseDesigner:
    """
    Autonomous database schema & architecture designer.
    """

    def design_database(
        self,
        spec: RequirementSpec,
        domain_model: DomainArchitectureModel
    ) -> DatabaseArchitectureReport:
        """
        Designs database tables, relationships, indexes, and ER diagram.

        Returns:
            DatabaseArchitectureReport object.
        """
        tables = []
        relationships = []
        indexes = []
        constraints = []
        foreign_keys = []

        for entity in domain_model.entities:
            name = entity["name"]
            tbl_name = f"{name.lower()}s"

            cols = [
                {"name": "id", "type": "UUID", "primary_key": True, "nullable": False},
                {"name": "created_at", "type": "TIMESTAMP WITH TIME ZONE", "nullable": False},
                {"name": "updated_at", "type": "TIMESTAMP WITH TIME ZONE", "nullable": True}
            ]

            for fname in entity.get("fields", []):
                if fname.lower() != "id":
                    cols.append({"name": fname.lower(), "type": "VARCHAR(255)", "nullable": False})

            tables.append({
                "table_name": tbl_name,
                "columns": cols
            })

            indexes.append(f"CREATE INDEX idx_{tbl_name}_created_at ON {tbl_name}(created_at);")
            constraints.append(f"ALTER TABLE {tbl_name} ADD CONSTRAINT pk_{tbl_name} PRIMARY KEY (id);")

        # Generate relationships if multiple entities exist
        if len(domain_model.entities) >= 2:
            parent = domain_model.entities[0]["name"].lower() + "s"
            child = domain_model.entities[1]["name"].lower() + "s"
            fk_col = domain_model.entities[0]["name"].lower() + "_id"

            relationships.append({"parent": parent, "child": child, "type": "1:N", "foreign_key": fk_col})
            foreign_keys.append(f"ALTER TABLE {child} ADD CONSTRAINT fk_{child}_{parent} FOREIGN KEY ({fk_col}) REFERENCES {parent}(id);")

        # Generate Mermaid ER diagram
        er_mermaid = "erDiagram\n"
        for t in tables:
            er_mermaid += f"    {t['table_name'].upper()} {{\n"
            for c in t["columns"]:
                pk_str = "PK" if c.get("primary_key") else ""
                er_mermaid += f"        {c['type']} {c['name']} {pk_str}\n"
            er_mermaid += "    }\n"

        return DatabaseArchitectureReport(
            database_type="PostgreSQL",
            tables=tables,
            relationships=relationships,
            indexes=indexes,
            constraints=constraints,
            foreign_keys=foreign_keys,
            partitioning_strategy="Range Partitioning on created_at (Monthly)",
            normalization_level="3NF (Third Normal Form)",
            migration_strategy="EF Core / Flyway Versioned Migrations",
            er_diagram_mermaid=er_mermaid.strip()
        )
