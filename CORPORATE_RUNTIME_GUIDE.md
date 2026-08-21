# Corporate Runtime Guide (v0.20.3)

## Quick Start for Solo Founders

The `CorporationKernel` is the highest-level entry point in the Universal AI Software Factory.

```python
from factory_corporation import CorporationKernel

# Instantiate & boot Corporate Kernel
kernel = CorporationKernel()
kernel.boot()

# Launch full corporate initiative
result = kernel.launch_corporate_initiative(
    company_name="Mishkat AI Corp",
    business_vision="AI Quran learning & voice analytics platform",
    industry_domain="EdTech Products",
    complexity="MEDIUM"
)

print(result)
# Output:
# {
#   "company_name": "Mishkat AI Corp",
#   "status": "CORPORATE_INITIATIVE_DELIVERED",
#   "council_cleared": True,
#   "simulation_passed": True,
#   "security_cleared": True,
#   "mrr_usd": 2990.0,
#   "arr_24_months_usd": 287040.0,
#   "gross_margin_percent": 96.0
# }

# Access Corporate Dashboard
dashboard = kernel.get_corporate_dashboard()
print("Corporate Health Index:", dashboard["corporate_health_index"])
```
