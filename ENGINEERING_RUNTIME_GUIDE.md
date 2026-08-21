# Engineering Runtime Guide (v0.20.1)

## Getting Started with Engineering OS

The Engineering OS powers the Autonomous Software Engineering Engine.

### 1. Initializing the OS Kernel

```python
from factory-engineering.engineering_engine import EngineeringEngine

# Initialize the engine and boot the Engineering OS
engine = EngineeringEngine()

# Start product creation from a business idea
product_info = engine.create_product(
    project_name="Mishkat",
    business_idea="AI Quran learning platform",
    complexity="MEDIUM"
)

print(product_info)
# Output:
# {
#   "project_id": "...",
#   "name": "Mishkat",
#   "state": "INITIALIZED",
#   "os_kernel_status": "ENGINEERING_OS_ACTIVE",
#   "hired_workforce_count": 8,
#   "organization_id": "org-..."
# }
```

### 2. Inspecting the Founder Command Center Console

```python
console = engine.get_founder_console()
print(console["company_status"])  # "OPERATIONAL"
print(console["telemetry_metrics"])  # DORA & Engineering Health KPIs
print(console["ai_economics"])  # Spending, Savings & ROI
```

### 3. Agent Lifecycle & Task Execution

```python
from factory-engineering.engineering_os import AgentRuntime, AgentState

agent_rt = AgentRuntime()

# Create managed agent
agent = agent_rt.create_agent("BackendDev-1", role="Backend Engineer", department="Backend")
print(agent.state)  # AgentState.READY

# Assign work
agent_rt.assign_work(agent.agent_id, {"id": "task-101", "name": "Build Auth API"})
print(agent.state)  # AgentState.BUSY

# Complete work
agent_rt.complete_work(agent.agent_id, result={"status": "success"}, cost=0.25)
print(agent.state)  # AgentState.IDLE
```

### 4. Running Pre-Execution Simulations

```python
from factory-engineering.engineering_os import OrganizationSimulator

sim = OrganizationSimulator()
report = sim.simulate("Mishkat", "AI Quran learning platform", complexity_rating="MEDIUM")

print(report.scenarios["expected"].duration_days)  # 30.0
print(report.scenarios["expected"].expected_roi_percent)  # 320.0%
```
