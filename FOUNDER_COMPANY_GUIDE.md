# Founder Company Guide (v0.20.2)

## Solo Founder Quick Start

The Autonomous Software Engineering Company allows a single founder to launch and operate a complete software business.

### 1. Launching a Business Vision

```python
from factory_company import CompanyEngine, CompanyModeType

# Instantiate the Master Company Engine
company = CompanyEngine()

# Set Execution Mode (e.g. Founder Mode for max velocity)
company.set_execution_mode(CompanyModeType.FOUNDER)

# Launch complete business vision
result = company.launch_company_vision(
    project_name="Mishkat",
    business_vision="AI Quran learning platform with interactive voice feedback",
    complexity="MEDIUM"
)

print(result)
# Output:
# {
#   "project_name": "Mishkat",
#   "status": "COMPANY_PRODUCT_DELIVERED",
#   "executive_approval": True,
#   "simulation_passed": True,
#   "governance_cleared": True,
#   "net_founder_profit_usd": 15961.0,
#   "projected_arr_usd": 29880.0,
#   "hired_teams_count": 10
# }
```

### 2. Inspecting the Founder Operating Dashboard

```python
dashboard = company.get_company_dashboard()

print("Company Status:", dashboard["company_name"])
print("Active Mode:", dashboard["mode"])
print("Governance State:", dashboard["governance_status"])
print("Company Health Score:", dashboard["company_health_score"])
```

### 3. Execution Profiles

* **Founder Mode**: High velocity, lean AI costs, 1-click approvals.
* **Startup Mode**: Fast MVP delivery with balanced growth metrics.
* **Agency Mode**: Strict milestone deadlines and client deliverable focus.
* **Enterprise Mode**: Zero-trust security, 99.99% SLAs, 7 board governance.
* **SaaS Mode**: Multi-tenant recurring revenue and MRR/ARR optimization.
* **Consulting Mode**: High architectural documentation and white-glove delivery.
* **Marketplace Mode**: Reusable template packaging for public distribution.
