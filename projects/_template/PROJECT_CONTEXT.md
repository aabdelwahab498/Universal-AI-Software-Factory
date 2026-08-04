# Project Context

## Overview
- **Project Name**: [Project Name]
- **Project ID**: [project-id]
- **Primary Domain**: [e.g., SaaS, Web App, Mobile App, AI Agent, Enterprise System]
- **Target Audience**: [Target Users / Customers]
- **Status**: [Onboarding | Active Development | Maintenance | Deprecated]

## Core Identity & Mission
[High-level summary of what this project does, its target problem, and its core business value.]

## Non-Negotiable Rules
1. **Contract First**: All inter-service communications MUST conform to OpenAPI/DTO contracts in `contracts/api-contracts/`.
2. **Factory Isolation**: Logic strictly belongs in designated factory directories (Frontend, Backend, AI, Mobile).
3. **No Direct Database Access from Frontend/Mobile**: All data queries pass through Backend or AI API endpoints.
4. **Documentation Updating**: Every feature addition or architectural change MUST update `ARCHITECTURE.md`, `CHANGELOG.md`, and `API_MAP.md`.
5. **Quality Gate Compliance**: No code gets merged without passing automated linting, unit tests, security scans, and contract verification.

## Primary Stakeholders & Technical Contacts
- **Engineering Lead**: [Lead Name]
- **Architect Lead**: [Architect Name]
- **Repository URL**: [Repo Link]
