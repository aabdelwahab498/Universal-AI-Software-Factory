"""
Seed Generator (v0.19.0)
Generates mock data seeders for database initialization.
"""

from typing import Dict, Any, List, Optional


class SeedGenerator:
    """
    Generates DB data seed files.
    """

    def generate_seed_data(self) -> str:
        """Generates seed SQL string."""
        return """INSERT INTO users (name, email) VALUES
('Admin User', 'admin@factory.io'),
('Test Developer', 'dev@factory.io');
"""
