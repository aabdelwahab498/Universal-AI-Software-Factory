# Universal AI Software Factory

An enterprise-grade, reusable AI-powered software engineering workspace capable of receiving, understanding, developing, maintaining, and deploying software projects across web, mobile, backend, AI, SaaS, and enterprise applications.

## Version
`0.20.9` — Universal AI Software Factory Production Hardening Sprint

## Root Directory Topology

```
Universal-AI-Software-Factory/
├── factory-runtime/            # Factory Production Runtime v0.20.4, Intelligence v0.20.5, Orchestration v0.20.6, Execution v0.20.7, Validation v0.20.8 & Hardening v0.20.9
│   ├── hardening/              # Production Hardening Subsystem (Repo Analysis, Code Intelligence, Security, CI/CD)
│   ├── benchmark/              # End-to-End Validation & SaaS Benchmark Generator
│   ├── tools/                  # Unified Agent Tools (FileSystemTool, GitTool, TerminalTool)
│   ├── workspace/              # Isolated Project Workspace Manager
│   ├── sandbox/                # Secure Execution Sandbox & Docker Readiness
│   ├── validation/             # Automated Code Validator & AST Syntax Checker
│   ├── artifacts/              # Artifact Versioning & Asset Tracking
│   ├── pipeline/               # End-to-End Code Generation Pipeline
│   ├── orchestration/          # Multi-Agent Workforce Orchestration
│   ├── intelligence/           # Persistent Intelligence Engine
│   ├── api/                    # FastAPI HTTP Control Server & REST Endpoints
│   ├── execution/              # Job Lifecycle Execution Engine & Persistent DB Store
│   └── llm/                    # Real LLM Provider Layer (OpenAI, Gemini, vLLM Local)
├── factory-corporation/        # Autonomous AI Corporation Kernel v0.20.3 (Enterprise Founder Edition)
├── factory-company/            # Autonomous Software Engineering Company v0.20.2 (Founder Edition)
├── factory-engineering/        # Autonomous Engineering Engine v0.20 & Engineering OS v0.20.1
├── factory-generation/         # Software Generation Engine v0.19 (Autonomous software factory)
├── factory-production/         # Production-Ready Enterprise Cloud Platform v0.18
├── factory-saas/               # AI Factory SaaS Platform & Multi-Tenant Business Layer v0.17
├── factory-devops/             # Enterprise DevOps & Delivery Platform v0.16
├── factory-workspace/          # Factory Workspace IDE & Developer Operating Environment v0.14
├── factory-cli/                # Executable Factory CLI v0.1 & Project Registry Engine
├── factory-core/               # Standards, rules, workflows, commands & memory engine
├── projects/                   # Active projects, templates & simulation platform
├── agents/                     # AI Agent governance definitions
├── contracts/                  # OpenAPI contract specifications & versioning rules
├── infrastructure/             # Docker, Nginx, deployment CI/CD, and monitoring specs
├── documentation/              # Architecture specifications & quality gates
├── tests/                      # Unified unit & integration test suite (383 tests)
├── CHANGELOG.md                # Release history (v0.20.9)
├── FACTORY_STATUS.md           # Live factory status audit report
├── LICENSE                     # MIT License
├── README.md                   # Workspace entrypoint documentation
└── VERSION                     # Version string (0.20.9)
```

## Reliable Engineering Platform (v0.20.9)

- **Repository Intelligence (`factory-runtime/hardening/repo_analyzer.py`)**: Automatic language, framework, dependency, and topology detection with technical debt analysis for existing codebases.
- **Code Intelligence Engine (`factory-runtime/hardening/code_intelligence.py`)**: AST symbol discovery and change impact risk analysis before code edits.
- **Security Hardening (`factory-runtime/hardening/security_hardening.py`)**: Role-based tool access control (RBAC), secret pattern redaction, and audit trail logging.
- **CI/CD Integration (`factory-runtime/hardening/cicd_integrator.py`)**: Automation manifest generation for GitHub Actions, GitLab CI, Docker compose, and deployment scripts.
- **Multi-Project Benchmarking (`factory-runtime/hardening/multi_project_benchmark.py`)**: Benchmark suite validating CRUD Apps, SaaS Platforms, and Enterprise Systems.

## Quick Start
1. **Run Unit Tests**: Run `python scratch/run_all_tests.py` (383 tests passing).
2. **Review Hardening Guide**: Read `PRODUCTION_HARDENING_GUIDE.md`.
3. **Run REST API**: `uvicorn factory-runtime.api.app:app --port 8000`.
