# Phase 3: AI Design Artifacts - Research

## Context
This phase implements the generation of technical design artifacts (LLD, OpenAPI, Mermaid diagrams) using AI. Based on the decisions from the discussion phase:
- Trigger: On-demand via a "Generate Artifacts" button
- UI Display: Dedicated tabs within the Story Detail view
- Format: Render Mermaid interactively, format Markdown nicely

## Codebase Analysis
- The frontend is located in `frontend/src/App.jsx`. It currently renders the `generatedCode` and `securityFindings` sequentially. It also tracks state using `runId` from the generation response.
- The backend has `GenerateResponse` and `PipelineRun` schemas. `PipelineRun` already has `design_artifacts: Optional[str] = None`.
- The generate endpoint in `backend/app/routes/generate.py` saves `run_id` to the DB.
- We need a new endpoint `/api/generate/artifacts` (POST) that accepts `run_id`, fetches the story details and generated code from the DB, generates the design artifacts (LLD, OpenAPI, Mermaid), saves it as JSON string into `pipeline_runs.design_artifacts`, and returns the artifacts.
- We need a new backend service `backend/app/services/artifact_generator.py` (similar to `security_reviewer.py`) that returns structured design artifacts (either mock or via LiteLLM).

## Technical Strategy
### Backend
1. **Model Updates**: Add `DesignArtifacts` schema to `schemas.py` and a new request/response model for the artifact generation endpoint.
2. **Artifact Generator Service**: Create `artifact_generator.py` with an `async def generate_artifacts(...)` function. It should return a structured dict containing `lld` (Markdown), `openapi` (YAML), and `mermaid` (Mermaid code). It should support `mock_mode`.
3. **Route Updates**: Add `@router.post("/artifacts")` in `generate.py`. Update the `pipeline_runs` table with the result.
4. **Dashboard Updates**: Ensure the "Designs Generated" metric in `dashboard.py` counts the number of pipeline runs where `design_artifacts IS NOT NULL`.

### Frontend
1. **State Updates**: Add `designArtifacts`, `generatingArtifacts` states in `App.jsx`.
2. **UI Updates**:
   - Add a "Generate Design Artifacts" button next to "Approve" and "Reject". It should be enabled only if `generatedCode` exists and `designArtifacts` doesn't exist.
   - Refactor the code viewer and security panel into a tabbed interface: `<div className="tabs">...</div>` with tabs for "Implementation Code", "Security Review", and "Design Artifacts" (only visible if artifacts exist).
   - Use `mermaid.js` or `react-mermaid` (we can just load the library or use a simple pre-built component, or just use `mermaid.initialize` in a useEffect). Let's use `mermaid` from npm (`npm install mermaid`).

## Dependencies
- Frontend requires `mermaid` for interactive rendering.

## Risks & Edge Cases
- State synchronization: Artifacts generation modifies the pipeline run, but we don't have realtime websockets. The frontend must fetch the updated run or use the endpoint response directly.
- Mermaid parsing: Raw text from LLMs often contains backticks (```mermaid) that need to be stripped before passing to mermaid.js.
