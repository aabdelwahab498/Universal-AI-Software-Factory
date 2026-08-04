# Repository Structure Reference

Canonical layout of the Universal AI Software Factory Workspace:

```
Universal-AI-Software-Factory/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── workflows/
│   │   ├── documentation-validation.yml
│   │   ├── factory-validation.yml
│   │   └── security-validation.yml
│   └── PULL_REQUEST_TEMPLATE.md
├── agents/                       # 11 Specialized AI Agent Specifications
├── contracts/                    # OpenAPI specifications & contract rules
├── docs/                         # Extended factory & git documentation
│   └── git/
│       ├── GIT_WORKFLOW.md
│       └── REPOSITORY_STRUCTURE.md
├── documentation/                # Master architectural manuals
├── factory-core/                 # Core engine
│   ├── commands/                 # 8 Command Workflows
│   ├── memory-engine/            # Session Continuity Engine
│   ├── rules/                    # Governance & Communication rules
│   ├── standards/                # Enterprise Stack Policy & Decision Matrix
│   ├── templates/                # Service & UI component templates
│   └── workflows/                # Standard operational procedures
├── infrastructure/               # Docker, Nginx gateway, CI/CD templates
├── projects/                     # Active projects, templates & test laboratory
│   ├── _template/                # Reusable project memory system
│   └── factory-test-platform/    # Simulation validation laboratory
├── CHANGELOG.md                  # Release history
├── CODE_OF_CONDUCT.md            # Contributor guidelines
├── CONTRIBUTING.md               # Contribution workflow
├── GITHUB_READINESS_REPORT.md    # Local release readiness report
├── GITHUB_SETUP_GUIDE.md         # Git repository setup guide
├── LICENSE                       # MIT License
├── README.md                     # Workspace entrypoint
├── SECURITY.md                   # Vulnerability reporting policy
└── VERSION                       # Semantic version string (0.1.0)
```
