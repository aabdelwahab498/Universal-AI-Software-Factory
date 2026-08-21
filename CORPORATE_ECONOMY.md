# Corporate Economy Guide (v0.20.3)

## Overview

The `CorporateEconomy` provides multi-horizon financial forecasting (3, 6, 12, and 24 months), cash flow accounting, gross/net margin tracking, and developer replacement savings for enterprise solo founders.

## Forecast Horizons Model

* **3-Month ARR**: Initial product rollout run rate.
* **6-Month ARR**: Market expansion trajectory ($1.8\times$ baseline).
* **12-Month ARR**: Full-scale SaaS penetration ($3.5\times$ baseline).
* **24-Month ARR**: Multi-product corporate portfolio scale ($8.0\times$ baseline).

## Usage Example

```python
from factory_corporation import CorporateEconomy

economy = CorporateEconomy()
forecast = economy.calculate_corporate_financials(active_companies_count=3, monthly_ai_spend=120.0)

print("Monthly MRR: $", forecast.mrr_usd)
print("12-Month ARR: $", forecast.months_12_arr_usd)
print("24-Month ARR: $", forecast.months_24_arr_usd)
print("Gross Margin:", forecast.gross_margin_percent, "%")
print("Total Dev Savings: $", forecast.total_developer_savings_usd)
```
