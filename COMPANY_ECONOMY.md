# Company Economy Guide (v0.20.2)

## Overview

The `CompanyEconomy` provides financial accounting, MRR/ARR forecasting, ROI calculation, and developer replacement savings for solo founders operating autonomous software businesses.

## Financial Formula Model

$$\text{Net Founder Profit} = \text{Developer Replacement Cost Saved} - \text{Total AI Execution Cost}$$

$$\text{Developer Saved Cost} = \text{Estimated Dev Hours} \times \$100.00/\text{hr}$$

$$\text{Gross Margin \%} = \left( \frac{\text{Developer Saved Cost} - \text{Total AI Cost}}{\text{Developer Saved Cost}} \right) \times 100\%$$

$$\text{ROI \%} = \left( \frac{\text{Net Founder Profit}}{\text{Total AI Cost}} \right) \times 100\%$$

## Financial Report Example

```python
from factory_company import CompanyEconomy

econ = CompanyEconomy()
forecast = econ.generate_financial_forecast(estimated_ai_cost=32.0, estimated_dev_hours=160.0)

print("Developer Cost Saved: $", forecast.developer_cost_saved_usd)
print("Total AI Cost: $", forecast.total_ai_cost_usd)
print("Net Founder Profit: $", forecast.net_founder_profit_usd)
print("Projected Annual ARR: $", forecast.projected_annual_arr_usd)
print("Gross Margin:", forecast.gross_margin_percent, "%")
```
