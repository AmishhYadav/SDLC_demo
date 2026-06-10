# Phase 3 Plan: AI Design Artifacts

## 1. Backend: API and Services
### `backend/app/models/schemas.py`
- Add `DesignArtifacts` schema with `lld` (str), `openapi` (str), and `mermaid` (str).
- Add `ArtifactsRequest` schema with `run_id` (int).
- Add `ArtifactsResponse` schema returning the `DesignArtifacts` inside it.

### `backend/app/services/artifact_generator.py` (New File)
- Create `async def generate_artifacts(story_title: str, code: str) -> dict`.
- Implement a mock mode that returns a static LLD, an OpenAPI spec, and a Mermaid diagram.
- Optionally add LiteLLM integration for actual AI generation if mock mode is off.

### `backend/app/routes/generate.py`
- Add new POST endpoint `/artifacts` that takes `ArtifactsRequest`.
- Query `pipeline_runs` to get `story_title` and `generated_code` for the given `run_id`.
- Call `generate_artifacts`.
- Update the `design_artifacts` JSON column in `pipeline_runs`.
- Return the artifacts.

### `backend/app/routes/dashboard.py`
- Update the `dashboard/metrics` route to count `designs_generated` by counting the number of `pipeline_runs` where `design_artifacts IS NOT NULL`.

## 2. Frontend: Packages and API
### `frontend/package.json`
- Install `mermaid` (`npm install mermaid`).

### `frontend/src/App.jsx`
- Add state variables: `designArtifacts` (null), `generatingArtifacts` (boolean).
- Implement `handleGenerateArtifacts` which calls `/api/generate/artifacts`.
- Update `handleGenerate` to reset `designArtifacts` to null.
- Move the Code and Security views into a new Tabbed layout structure inside the `.story-detail` area.
  - Tab 1: Implementation Code
  - Tab 2: Security Review
  - Tab 3: Design Artifacts (Only show tab if `designArtifacts` is not null)
- Add a "Generate Design Artifacts" button below the tabs or next to the approval buttons.
- Render the `designArtifacts.lld` and `designArtifacts.openapi` using `<pre>` tags or markdown rendering.
- Render `designArtifacts.mermaid` using a `useEffect` hook with `mermaid.initialize` and `mermaid.contentLoaded()` or simply `mermaid.render()`.

### `frontend/src/index.css`
- Add styling for the tabs component (`.tabs`, `.tab-headers`, `.tab-content`, `.tab-button`, `.tab-button--active`).
- Add styling for the artifact sections (`.artifact-section`, `.mermaid-diagram`).

## 3. Verification
- **Unit/Integration**: The backend endpoints return 200 OK and properly update the DB.
- **UI/UX**: The new tabs render correctly, the generate button works, the mermaid diagram renders properly in the browser, and the dashboard designs count increases.
