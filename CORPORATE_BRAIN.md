# Corporate Brain Guide (v0.20.3)

## Overview

The `CorporateBrain` is the unified organizational memory network that merges Knowledge Graphs, Engineering Memory, Company Memory, Decision Records (ADRs), Artifacts, Metrics, Prompt Libraries, Pattern Libraries, Architecture Libraries, and Market/Customer Intelligence into a single queryable intelligence store.

## Knowledge Domains

* `ARCHITECTURE`
* `PATTERN`
* `PROMPT`
* `DECISION`
* `FINANCIAL`
* `MARKET`
* `CUSTOMER`
* `METRIC`

## Querying the Corporate Brain

```python
from factory_corporation import CorporateBrain

brain = CorporateBrain()

# Query across all knowledge domains
results = brain.query_brain("Clean Microservices")

for record in results:
    print("Domain:", record.knowledge_domain)
    print("Title:", record.title)
    print("Content:", record.content)
```
