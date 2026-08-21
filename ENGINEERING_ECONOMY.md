# Engineering Economy Guide (v0.20.1)

## AI Economics Framework

The Engineering Economy subsystem provides real-time financial transparency, ROI estimation, and cost accounting for autonomous engineering projects.

### Cost Breakdown Formula

Total AI Execution Cost is calculated as:

$$\text{Total AI Cost} = \text{Token Cost} + \text{Model Overhead} + \text{Compute Infra Cost} + \text{Storage Cost}$$

Where:
* **Token Cost**: $\frac{\text{Tokens Used}}{1,000,000} \times \$2.00$
* **Compute Infra Cost**: $\text{Hours Executed} \times \$0.50/\text{hr}$
* **Estimated Human Cost**: $\text{Estimated Hours} \times \text{Senior Engineer Hourly Rate (\$100/hr)}$
* **Estimated Savings**: $\max(0, \text{Estimated Human Cost} - \text{Total AI Cost})$
* **ROI Percentage**: $\left( \frac{\text{Estimated Savings}}{\text{Total AI Cost}} \right) \times 100\%$

### Example Cost Calculation

For a 20-hour engineering task generating 1,000,000 tokens across 1 hour of compute execution:

* **Token Cost**: $2.00
* **Model Overhead**: $0.40
* **Infra Cost**: $0.50
* **Storage Cost**: $0.02
* **Total AI Cost**: **$2.92**
* **Estimated Human Cost**: $2,000.00
* **Net Founder Savings**: **$1,997.08**
* **Project ROI**: **68,393%**
