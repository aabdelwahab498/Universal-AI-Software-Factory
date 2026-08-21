# Company Strategy Guide (v0.20.2)

## Overview

The `StrategyEngine` validates business model feasibility, market sizing, competitive advantage, pricing strategy, and commercial risks before any software engineering occurs.

## Market Analysis Pipeline

1. **Vision Engine**: Formulates strategic vision statements.
2. **Market Sizing (TAM/SAM/SOM)**:
   - **TAM (Total Addressable Market)**: Global market capacity.
   - **SAM (Serviceable Addressable Market)**: Target segment capacity.
   - **SOM (Serviceable Obtainable Market)**: Projected 12-month share.
3. **Competitor Matrix**: Maps direct/indirect competitors, pinpoints weaknesses, and establishes autonomous AI unfair advantages.
4. **Customer Personas**: Defines target customer roles, pain points, and Jobs-to-be-Done (JTBD).
5. **Pricing Engine**: Formulates multi-tier subscription and metered usage pricing models.
6. **Risk Analysis**: Identifies commercial, technical, and operational risks with actionable mitigations.

## Usage Example

```python
from factory_company import StrategyEngine

strat = StrategyEngine()
report = strat.analyze_business_idea("Mishkat", "AI Quran learning platform")

print("Viability Score:", report.commercial_viability_score)
print("Target Market SOM:", report.target_market["som_usd"])
print("Pricing Strategy:", report.pricing_strategy)
```
