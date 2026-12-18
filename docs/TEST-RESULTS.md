# Test Results

This document records scenarios exercised during local development. It is a project test record, not a claim of a fully automated test suite.

| Area | Scenario | Observed result |
|---|---|---|
| Intake | Valid employee request | Accepted and persisted |
| Intake | Missing/invalid required fields | Validation path returns a client error |
| Intake | Duplicate employee ID | Duplicate response; no second onboarding row |
| Manager review | Approve | Onboarding request updated and AI assessment invoked |
| Manager review | Reject | Request marked rejected; provisioning not invoked |
| Database reliability | Valid employee ID update | `update_result = UPDATED`; workflow continues |
| Database reliability | Non-existent employee ID | `update_result = UPDATE_FAILED`; Stop And Error terminates the flow |
| AI assessment | Engineering access request | Policy documents retrieved; structured recommendation produced |
| AI validation | Valid response schema and matching employee ID | Response accepted structurally; policy risk still routes to human review |
| Policy review | Human approval with reduced access | `approved_access` stores only the approved value |
| Audit | Original request vs final approved access | Original request retained separately from approved access |
| Provisioning | Approved access passed to mock API | API returns HTTP 201 and record contains the approved access |
| API duplicate | Existing employee ID | HTTP 409 returned and formatted as duplicate |
| API resilience | Simulated connection failure | Bounded retry path exercised |
| Observability | API metrics | `/metrics` exposes request counters and duration histogram |
| Error handling | Workflow failure | Workflow 99 records error details and prepares alert payload |
| Persistence | Docker Compose restart | PostgreSQL and n8n workflow/credential state persisted |
| CI | GitHub Actions | Python validation/compile checks passed |

## Representative audit outcome

For test employee `EMP-AUDIT-TEST-003`:

- Original manager request: `Engineering repository, development environment`
- Human-approved access: `Development environment`
- Policy review status: `APPROVED`
- Reviewer decision: `Approve`
- Reviewer: `GW`
- Mock HR API record: `approvedAccess` was `Development environment`

This demonstrates that the original request is retained for audit while only the human-approved access is sent to the mock API.

## Test data

All names, email addresses and employee IDs used in the project are synthetic. Do not use real employee personal data in the demonstration environment.

## Known test limitations

- Workflow 08 tests the `/health` retry configuration; it is not a complete automated retry test suite.
- The API's employee store is in-memory and resets when the API container restarts.
- The model's output is schema-validated, not independently fact-checked against every policy clause.
- No live identity-provider provisioning has been tested.
