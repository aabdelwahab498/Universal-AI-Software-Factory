"""
GraphQL Generator (v0.19.0)
Generates GraphQL schema definitions, Queries, and Mutations.
"""

from typing import Dict, Any, List, Optional


class GraphQLGenerator:
    """
    Generates GraphQL Schema definition string.
    """

    def generate_graphql_schema(self, entity_name: str = "User") -> str:
        """Generates GraphQL schema SDL string."""
        return f"""type {entity_name} {{
  id: ID!
  name: String!
  email: String!
}}

type Query {{
  get{entity_name}s: [{entity_name}!]!
  get{entity_name}(id: ID!): {entity_name}
}}

type Mutation {{
  create{entity_name}(name: String!, email: String!): {entity_name}!
}}
"""
