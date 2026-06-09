# AI Engineering Pilot Demo

## What This Is
This is a full-stack web application (React/Vite frontend + FastAPI/Python backend) designed as an end-to-end demonstration of a 90-day AI Engineering roadmap. It showcases an Agentic SDLC workflow to stakeholders by walking through Azure DevOps user story selection, AI code generation, GitHub commits, AI security review, and AI design artifact generation.

## Core Value
Demonstrate a complete, automated Agentic SDLC workflow to stakeholders, proving how AI can integrate with existing tools (ADO, GitHub) to accelerate software delivery and review.

## Requirements

### Validated
- [x] Provide a pluggable abstraction layer for AI models (Claude/OpenAI/Gemini) that initially uses mock responses to accelerate UI/flow development, then actual APIs (Validated in Phase 1)
- [x] Phase 1: Implement AI code generation for selected stories and commit to GitHub (Validated in Phase 1)
- [x] Phase 1: Implement human-in-the-loop review interface for AI outputs (Validated in Phase 1)
- [x] Implement a dashboard to display workflow metrics (stories processed, code generated, vulnerabilities detected, designs generated, approval status, timestamps) (Validated in Phase 1)

### Active
- [ ] Connect to Azure DevOps to read/select User Stories
- [ ] Connect to real GitHub repository to store generated code and create feature branches
- [ ] Phase 2: Implement AI security review (vulnerability detection, code smells, remediation suggestions)
- [ ] Phase 3: Implement AI design artifact generation (Low Level Design, OpenAPI specs, Mermaid diagrams)

### Out of Scope
- Production scale deployment — This is a pilot/POC designed for rapid implementation and stakeholder presentation, not enterprise-scale usage.
- Complex database persistence — SQLite will be used for simplicity since the focus is on the workflow.

## Context
This project serves as a showcase of the 90-day AI Engineering roadmap. The architecture must be modular enough to allow initial mocking of AI responses for rapid flow validation, while integrating with real Azure DevOps and GitHub systems from the start.

## Constraints
- **Tech Stack**: React + Vite (Frontend), FastAPI + Python (Backend), SQLite (Database) — To maintain simplicity and rapid iteration for a demo.
- **Integrations**: Must use real Azure DevOps and GitHub connections for authenticity, even while AI responses might initially be mocked.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Use real ADO & GitHub connections | Enhances the realism and impact of the demo for stakeholders compared to mocking them. | — Pending |
| AI Provider Abstraction Layer | Allows the team to rapidly build the flow using mocked data before wiring up actual LLM calls. | — Implemented (Phase 1) |
| SQLite for Database | Minimizes operational overhead since this is a POC/demo. | — Implemented (Phase 1) |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-06-09 after initialization*
