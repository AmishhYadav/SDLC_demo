# Phase 1: Technical Research

## Architecture Overview
This phase establishes the foundational Walking Skeleton of the AI Engineering Pilot Demo. It connects a React (Vite) frontend to a FastAPI (Python) backend using SQLite for local state. The backend interfaces with Azure DevOps (via PAT), GitHub (via PAT), and LiteLLM (for AI code generation).

## Azure DevOps Integration
- **Auth:** Personal Access Token (PAT) via Basic Auth.
- **Endpoint:** `https://dev.azure.com/{organization}/{project}/_apis/wit/wiql?api-version=7.0` (to fetch stories in current sprint).
- **Strategy:** Use WIQL (Work Item Query Language) to select all active user stories in the current sprint.

## GitHub Integration
- **Auth:** Personal Access Token (PAT) with `repo` scope.
- **Library:** `PyGithub` makes branch and PR creation straightforward in Python.
- **Strategy:** 
  1. Fetch repo reference.
  2. Create a new branch `feature/ai-gen-story-{id}` from `main`.
  3. Commit the generated code to the new branch.
  4. Create a Draft Pull Request using `repo.create_pull()`.

## AI Integration (LiteLLM)
- **Library:** `litellm` (See AI-SPEC.md for exact configuration).
- **Mock Mode:** Implement a mock toggle to return predefined code strings instantly to bypass API costs/latency during rapid UI development and standard demos.

## Frontend UI
- **Tech Stack:** React + Vite, Vanilla CSS.
- **Layout:** Two-pane or three-pane dashboard. Sidebar for selecting the ADO story; main area for the side-by-side diff view of the generated code.
- **State Management:** Simple React `useState` and `useEffect` for fetching from FastAPI. 

## Walking Skeleton Considerations
- Because this is the first phase, we must prove end-to-end connectivity.
- A single "Hello World" flow (e.g., fetching 1 story, generating 1 mock file, creating 1 branch) should be built before adding the full UI polish.
