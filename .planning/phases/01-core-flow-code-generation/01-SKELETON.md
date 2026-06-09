# Walking Skeleton: Phase 1

> This project is operating in MVP mode. Because this is Phase 1 of a new project, we must establish a Walking Skeleton before building feature depth.

## What is a Walking Skeleton?
A Walking Skeleton is the thinnest possible end-to-end slice of the system. It proves that all architectural layers (UI, API, Data, Integrations) are connected and can communicate. It is NOT a prototype; it is the actual production foundation that we will build upon.

## The Skeleton Path
For this AI Engineering Pilot Demo, the skeleton must prove:
1. The React frontend can successfully send a request to the FastAPI backend.
2. The FastAPI backend can execute a mock LiteLLM code generation.
3. The response is successfully returned and displayed on the React frontend.

## Implementation Steps
1. Create a simple `index.html` and `App.jsx` in the React frontend with a single "Test AI Gen" button.
2. Create a `/api/generate-mock` endpoint in FastAPI that returns `{"code": "print('Hello Skeleton')"}`.
3. Click the button, verify the payload returns and is printed to the screen.

Once this path is proven, we will proceed to Task 2 in the Phase 1 Plan and begin filling in the real ADO/GitHub and UI components.
