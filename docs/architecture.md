# Architecture and Design

## Overview

The platform models a controlled employee onboarding process. n8n coordinates the workflow; PostgreSQL is the system of record for onboarding and policy-review state; a FastAPI service simulates the downstream HR system; and a local Ollama model provides policy-assessment recommendations.

## Main sequence

1. HR submits an employee record to the intake webhook.
2. Workflow 02 validates required fields and checks for an existing employee ID.
3. A new request is stored with status `RECEIVED`.
4. A manager reviews the requested access and approves or rejects the onboarding request.
5. The approval update writes the manager decision and original requested access. A zero-row update is treated as a failure and stops the flow.
6. On manager approval, Workflow 04 loads policy files and asks the local model to assess each requested item.
7. The response is parsed and structurally validated. Uncertainty, unsupported requests, missing information or security concerns require human review.
8. A policy review is stored in PostgreSQL with status `PENDING_POLICY_REVIEW`.
9. Workflow 05 presents the assessment and original request to a human reviewer.
10. The reviewer records a decision and the final approved access. The original request is not overwritten.
11. If approved, Workflow 05 calls Workflow 03, passing the final approved access to the mock HR API. If rejected, provisioning is not called.

## Data ownership

### `onboarding_requests`

Stores the intake and manager-approval record, including employee identity, role, start date, manager, status, original `requested_access`, reviewer and comments.

### `onboarding_policy_reviews`

Stores the AI assessment and subsequent human decision. Important fields include:

- `review_status`
- `overall_assessment`
- `recommendations` (JSONB)
- `missing_information` (JSONB)
- `security_concerns` (JSONB)
- `review_summary`
- `reviewed_by`
- `reviewer_decision`
- `reviewer_comments`
- `approved_access`
- `reviewed_at`

The employee foreign key links the policy review to the onboarding request.

### `workflow_error_logs`

Stores workflow name, execution ID, error message and timestamp for errors received by Workflow 99.

## Trust boundaries and controls

- The HR intake webhook is an external entry point and validates its payload.
- The model receives employee/request context and policy text, but cannot approve or provision.
- The model output is treated as untrusted input and parsed/validated before routing.
- Human approval is required when policy interpretation is uncertain or an item needs further approval.
- The final approved access value is passed to the mock API separately from the original request.
- The mock API validates employee data and rejects duplicate employee IDs.
- Correlation IDs connect workflow activity with API logs.

## Failure behaviour

- Invalid intake returns a validation response.
- Duplicate intake is identified before creating a second onboarding request.
- A failed manager approval database update is stopped explicitly.
- An unsafe or uncertain AI assessment is saved for human review.
- API duplicate responses are distinguished from retryable failures.
- Connection failures and server errors are eligible for retry in Workflow 03; non-retryable errors are formatted as failures.
- Workflow 99 stores error details and prepares an alert payload.

## Current boundaries

This is a local simulation. It does not create real user accounts or assign real permissions. The API employee store is in-memory. Keycloak is present in the Compose environment but is not wired into this workflow. Review-form access controls are suitable for local testing only.
