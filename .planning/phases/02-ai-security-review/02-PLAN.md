# Phase 2: AI Security Review - Plan

## Goal
Integrate an AI Security Review capability into the pipeline. The review will run synchronously immediately after code generation and will scan for vulnerabilities, code smells, and performance bugs. It will employ a "soft block" approach—displaying a warning banner in the frontend if high-severity issues are found, but still allowing the user to approve the code. Findings will be displayed in a summary panel alongside the code viewer.

## Proposed Changes

### Database & Schemas
#### [MODIFY] backend/app/models/schemas.py
- Add `SecurityFinding` schema (severity, type, message, line).
- Update `GenerateResponse` to include `security_score` and `security_findings`.

### Backend Services & Routes
#### [NEW] backend/app/services/security_reviewer.py
- Create a new service with a `review_code()` function.
- Implements LiteLLM calls structured to return JSON with a `score` and `findings` array.
- Includes a mock fallback identical to the generator approach.

#### [MODIFY] backend/app/routes/generate.py
- Import and invoke `security_reviewer.review_code()` synchronously right after `generate_code()`.
- Update the `INSERT INTO pipeline_runs` query to persist the `security_score` and `security_findings` columns (storing findings as JSON).

#### [MODIFY] backend/app/routes/dashboard.py
- Update the vulnerabilities metric calculation to count the total number of findings across runs, rather than just runs that have findings.

### Frontend
#### [MODIFY] frontend/src/App.jsx
- **State:** Add `securityScore` and `securityFindings` to state.
- **API Call:** Capture these fields from the `/api/generate/` response.
- **UI:**
  - Introduce a new "Security Summary Panel" rendering beside or below the code viewer, listing the findings with color-coded severity icons.
  - Implement the "Soft Block" warning banner above the "Approve" button if any finding has a `severity === 'high'`, ensuring the approve button itself remains enabled.

## Verification Plan

### Manual Verification
1. **Mock Flow:** Start the app with `MOCK_MODE=true`. Select a story, click Generate, and verify the mock security review completes and the frontend displays the mock vulnerabilities panel.
2. **Warning Banner:** Ensure the soft block banner appears if a mock high-severity finding is returned.
3. **Approval:** Verify that the Approve button remains clickable despite the warning.
4. **Metrics:** Check the dashboard to ensure the "Vulnerabilities" counter correctly totals the findings.
