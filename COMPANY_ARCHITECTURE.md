# Company Architecture Guide (v0.20.2 - Founder Edition)

## Overview

The **Autonomous Software Engineering Company (v0.20.2)** represents the highest architectural layer of the Universal AI Software Factory. It elevates the platform from an Engineering OS (`factory-engineering/`) into a self-operating AI software company (`factory-company/`) designed for solo founders.

## Hierarchy Model

```
                                  Founder (Solo Executive)
                                             │
                                     CompanyEngine
                                             │
                                      Executive Board
                      (CEO, CTO, CPO, Chief Architect, CAIO, CSO, CQO, CDO, CFO)
                                             │
┌─────────────────────────┬──────────────────┴─────────────────┬────────────────────────┐
│     Strategy Engine     │        Product Discovery           │    Company Planning    │
│ (Vision, Market, Sizing)│ (JTBD, PRD, Scopes, Acceptance)    │(Portfolio, Milestones) │
├─────────────────────────┼────────────────────────────────────┼────────────────────────┤
│  Digital Twin Simulator │      Company Economy Engine        │   Governance Framework │
│(Bottleneck/Risk Predict)│ (MRR/ARR, Savings, Profit, Burn)   │  (7 Quality Boards)    │
├─────────────────────────┼────────────────────────────────────┼────────────────────────┤
│   Company Knowledge     │     Team Engine & Bidding          │     Execution Modes    │
│(Organizational Memory)  │ (Self-Organizing Team Capacity)    │ (Founder, Startup, etc)│
└─────────────────────────┴────────────────────────────────────┴────────────────────────┘
                                             │
                                    EngineeringOSKernel
                                             │
                                     Generation Engine
                                             │
                                   Production Artifacts
```

## Subsystem Responsibilities

1. **Executive Board (`company_executive/`)**: 9 C-suite decision makers owning strategy, engineering standards, cybersecurity, and financial approvals.
2. **Strategy Engine (`company_strategy/`)**: Commercial viability, TAM/SAM/SOM market sizing, pricing strategies, and risk analysis prior to engineering execution.
3. **Product Discovery (`company_product/`)**: Automatic generation of Personas, JTBD, PRDs, Roadmap, Feature Trees, MVP/V2/V3 Scopes, and Acceptance Criteria.
4. **Company Planning (`company_planning/`)**: Portfolio, Program, Capacity, Release, and Milestone tracking.
5. **Company Knowledge (`company_knowledge/`)**: Organizational memory network that records retrospective learnings and evolves design patterns, prompt templates, and coding standards after every project.
6. **Team Engine & Bidding (`company_teams/`)**: Dynamic scaling of 10 specialized virtual teams (Backend, Frontend, AI, DB, Security, QA, DevOps, Arch, UX, Data) with capability-matched task bidding.
7. **Company Economy (`company_economy/`)**: Financial accounting forecasting Token/Cloud costs vs. Senior Developer replacement rates ($100/hr), calculating founder net profits, MRR, ARR, and gross margins.
8. **Digital Twin Simulator (`company_simulation/`)**: Pre-execution simulation predicting duration, costs, risks, bottlenecks, and probability of success before allocating compute.
9. **Governance Framework (`company_governance/`)**: 7 Governance Boards (Architecture, Security, Release, Financial, Steering, Ethics, Founder Approval).
10. **Execution Modes (`company_modes/`)**: 7 profile configurations (Founder, Startup, Agency, Enterprise, SaaS, Consulting, Marketplace).
