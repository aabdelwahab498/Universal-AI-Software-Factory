# Production Hardening Guide (v0.20.9 Reliable Engineering Platform)

## Overview

The **Production Hardening Sprint (v0.20.9)** transforms the Universal AI Software Factory into a **Reliable Engineering Platform**. It introduces deep repository analysis for existing codebases, AST symbol discovery and change impact analysis prior to editing, role-based security RBAC controls with automated secret redaction, and multi-cloud CI/CD pipeline automation.

## Architecture

```
                       Production Hardening Subsystem (`factory-runtime/hardening/`)
                                       │
 ┌──────────────────────┬──────────────┴───────────────┬────────────────────────┐
 │ Repo Analyzer        │ Code Intelligence            │ Security Hardening     │ CI/CD & Benchmarks     │
 │ (`repo_analyzer.py`) │ (`code_intelligence.py`)     │ (`security_hardening`) │ (`cicd_integrator.py`, │
 │                      │                              │                        │  `multi_project_...`)  │
 └──────────────────────┴──────────────────────────────┴────────────────────────┴────────────────────────┘
```

## 1. Repository Intelligence & Topology Analysis

```python
from hardening import RepositoryAnalyzer

analyzer = RepositoryAnalyzer(repo_path="/path/to/existing/repo")
report = analyzer.analyze_repository()

print("Languages:", report.detected_languages)
print("Frameworks:", report.detected_frameworks)
print("Technical Debt:", report.technical_debt_items)
```

## 2. AST Symbol Discovery & Change Impact Analysis

Before performing code edits, the agent analyzes what symbols exist and evaluates breaking risks:

```python
from hardening import CodeIntelligenceEngine

ci = CodeIntelligenceEngine(workspace_root="/path/to/workspace")
symbols = ci.discover_symbols(file_content)
impact = ci.analyze_modification_impact("src/service.py", "calculate_total")

print("Risk Level:", impact.risk_level)
print("Dependent Files:", impact.dependent_files)
```

## 3. Security Hardening & Secret Redaction

```python
from hardening import SecurityHardeningEngine

sec = SecurityHardeningEngine()
allowed = sec.authorize_agent_action("backend_engineer", "create_file")
masked_text = sec.mask_secrets("api_key='sk_live_1234567890abcdef'")

print("Masked output:", masked_text)
```

## 4. CI/CD Manifest Generation

```python
from hardening import CICDIntegrator

integrator = CICDIntegrator()
manifests = integrator.generate_pipeline_manifests("proj-mishkat", "Mishkat SaaS")

print("GitHub Actions:", manifests.github_workflow_path)
print("GitLab CI:", manifests.gitlab_ci_path)
```
