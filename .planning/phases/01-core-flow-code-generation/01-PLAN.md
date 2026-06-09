# Phase 1 Plan: Core Flow & Code Generation

**Mode:** mvp (Walking Skeleton)

## 1. Project Scaffolding & Walking Skeleton
- **Task 1.1:** Initialize the FastAPI backend project structure.
- **Task 1.2:** Initialize the React + Vite frontend project structure.
- **Task 1.3:** Configure CORS and the Vite proxy so the frontend can call the backend.
- **Task 1.4:** Implement the Walking Skeleton (defined in `01-SKELETON.md`): A single round-trip API call from the React UI to the backend that hits a mock LiteLLM endpoint and returns a status to the UI.

## 2. Integrations Service
- **Task 2.1:** Build the Azure DevOps service client using PAT authentication to fetch active sprint stories via WIQL.
- **Task 2.2:** Build the GitHub service client using `PyGithub` to create feature branches, commit code, and open Draft PRs.

## 3. AI Service Abstraction
- **Task 3.1:** Implement the AI Generator service using `litellm`.
- **Task 3.2:** Add `mock_mode` toggle logic to bypass external API calls during demo scenarios, returning predefined Python code.

## 4. UI Implementation (Vanilla CSS)
- **Task 4.1:** Implement the global design tokens (colors, typography, spacing) defined in `01-UI-SPEC.md`.
- **Task 4.2:** Build the Sidebar component to list active ADO stories.
- **Task 4.3:** Build the Main Dashboard area to show the selected story and the "Generate Code" action.
- **Task 4.4:** Build the side-by-side Diff Viewer component for the human-in-the-loop review.
- **Task 4.5:** Wire the Approve ("Draft PR") and Reject actions to the backend.

## 5. End-to-End Wiring
- **Task 5.1:** Connect the UI actions to the full backend workflow: Fetch ADO -> AI Gen -> GitHub PR.
