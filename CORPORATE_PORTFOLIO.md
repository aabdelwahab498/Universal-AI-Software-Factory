# Corporate Portfolio Guide (v0.20.3)

## Overview

The `CorporatePortfolio` manages multi-company software assets, including Products, Programs, SDKs, Plugins, Workflow Templates, and Knowledge Packs.

## Usage Example

```python
from factory_corporation import CorporatePortfolio

portfolio = CorporatePortfolio()

# List SDK assets
sdks = portfolio.list_portfolio_by_type("SDK")
for sdk in sdks:
    print(sdk.asset_name, sdk.version, sdk.company_owner)

# Register new asset
new_plugin = portfolio.register_asset("DAST Audit Plugin", "PLUGIN", "Enterprise SaaS Labs", "1.5.0")
```
