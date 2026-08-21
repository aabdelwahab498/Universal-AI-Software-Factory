from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class DatabaseTable:
    name: str
    columns: List[Dict[str, str]]
    primary_key: str
    foreign_keys: List[Dict[str, str]] = field(default_factory=list)

@dataclass
class DatabaseSchema:
    database_engine: str
    tables: List[DatabaseTable] = field(default_factory=list)
    migrations: List[str] = field(default_factory=list)

class DatabaseDesigner:
    """
    Generates relational database schemas, table definitions, foreign key constraints, and migrations.
    """
    def design_database(self, database_engine: str = "PostgreSQL") -> DatabaseSchema:
        users_table = DatabaseTable(
            name="users",
            columns=[
                {"name": "id", "type": "UUID"},
                {"name": "email", "type": "VARCHAR(255)"},
                {"name": "password_hash", "type": "VARCHAR(255)"},
                {"name": "created_at", "type": "TIMESTAMP"}
            ],
            primary_key="id"
        )

        projects_table = DatabaseTable(
            name="projects",
            columns=[
                {"name": "id", "type": "UUID"},
                {"name": "name", "type": "VARCHAR(255)"},
                {"name": "owner_id", "type": "UUID"},
                {"name": "created_at", "type": "TIMESTAMP"}
            ],
            primary_key="id",
            foreign_keys=[{"column": "owner_id", "references": "users(id)"}]
        )

        migrations = [
            "CREATE TABLE users (id UUID PRIMARY KEY, email VARCHAR(255) UNIQUE NOT NULL, password_hash VARCHAR(255) NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);",
            "CREATE TABLE projects (id UUID PRIMARY KEY, name VARCHAR(255) NOT NULL, owner_id UUID REFERENCES users(id), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);"
        ]

        return DatabaseSchema(
            database_engine=database_engine,
            tables=[users_table, projects_table],
            migrations=migrations
        )
