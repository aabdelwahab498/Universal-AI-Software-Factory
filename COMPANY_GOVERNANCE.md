# Company Governance Guide (v0.20.2)

## Overview

The `GovernanceFramework` enforces multi-board quality, security, release, and financial gates across 7 specialized governance boards prior to code deployment.

## Governance Boards

1. **Architecture Review Board**: Verifies DDD context boundaries and clean microservices design.
2. **Security Review Board**: Enforces zero-trust, DAST vulnerability scanning, and OWASP compliance.
3. **Release Board**: Inspects CI/CD pipeline readiness and deployment manifests.
4. **Financial Board**: Audits AI compute expenditure against budget caps.
5. **Technical Steering Committee**: Validates long-term technical roadmap alignment.
6. **AI Ethics Committee**: Ensures responsible AI agent execution and data privacy.
7. **Founder Approval Board**: Final approval gate for product release.

## Usage Example

```python
from factory_company import GovernanceFramework

gov = GovernanceFramework()
clearance = gov.run_governance_review("Mishkat", {"status": "Complete"})

print("Governance Cleared:", clearance["governance_cleared"])
print("Approved Boards:", clearance["approved_boards"], "/ 7")
```
