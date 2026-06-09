# Phase 2: AI Security Review - Context

## Domain
AI Security Review capability (vulnerability detection, code smells, remediation suggestions) integrated into the generation pipeline.

## Implementation Decisions

### Pipeline Integration
- **Decision:** Run it synchronously right after generation.
- **Rationale:** Keeps the demo simple and straightforward without requiring websocket polling, despite a slight latency increase during generation.

### Blocking Behavior
- **Decision:** Soft block (show a warning banner, but still allow approval).
- **Rationale:** Ensures users are warned about issues without strictly preventing them from continuing the demonstration flow.

### Display Format
- **Decision:** Summary panel.
- **Rationale:** Show a list of issues next to the code viewer, avoiding the complexity of inline diff annotations while still providing clear visibility of the findings.

### Review Scope
- **Decision:** General review.
- **Rationale:** Report security vulnerabilities, code smells, and performance bugs rather than strictly focusing only on OWASP Top 10.

## Canonical References
- ROADMAP.md
- PROJECT.md
