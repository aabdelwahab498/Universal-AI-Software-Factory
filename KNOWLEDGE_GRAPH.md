# Knowledge Graph Guide (v0.20.1)

## Overview

The `KnowledgeGraph` is an organizational memory network that connects engineering patterns, architectures, solutions, incidents, and technologies using typed nodes and relational edges.

## Node Types

* `Projects`
* `Architectures`
* `Patterns`
* `Technologies`
* `Frameworks`
* `Problems`
* `Solutions`
* `Incidents`
* `Reviews`
* `Developers`
* `Customers`
* `Domains`

## Edge Relations

* `Uses`
* `Depends On`
* `Replaces`
* `Improves`
* `Derived From`
* `Failed Because`
* `Succeeded Because`
* `Referenced By`

## Usage Example

```python
from factory-engineering.engineering_os import KnowledgeGraph

kg = KnowledgeGraph()

# Add knowledge nodes
arch_node = kg.add_node("Architectures", "Clean Architecture", {"pattern": "DDD"}, tags=["architecture", "ddd"])
db_node = kg.add_node("Technologies", "PostgreSQL", {"type": "RDBMS"}, tags=["database"])

# Connect with relation
kg.add_relation(arch_node.node_id, db_node.node_id, "Uses")

# Query knowledge
results = kg.search_knowledge("architecture")
related = kg.get_related(arch_node.node_id)
```
