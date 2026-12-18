# Workflow Reference

## 02 — HR Intake Webhook

**Entry:** `POST /webhook/onboarding-request` (production webhook URL; use the n8n test URL while testing).

**Responsibilities**
- Generate and propagate a correlation ID.
- Validate the required employee fields.
- Check whether the employee ID already exists.
- Return validation or duplicate responses without creating another record.
- Insert a new onboarding request.
- Collect manager decision, requested access, reviewer and comments.
- Update onboarding status and original requested access.
- Verify that the database update matched a record; stop with an error if it did not.
- On manager approval, invoke Workflow 04.
- Route safe AI assessments to Workflow 03 and assessments requiring review to the policy-review table.
- Manager rejection updates the request as rejected and does not provision.

**Important data distinction:** `requested_access` is the manager's original request. It must not be replaced with the narrower final human-approved access.

## 03 — HR API Integration

**Entry:** Execute Workflow trigger, with a manual trigger for isolated testing.

**Responsibilities**
- Normalise incoming employee fields.
- POST employee details to `http://hr-api:8000/employees`.
- Pass `X-Correlation-ID`.
- Include `approvedAccess` when supplied by Workflow 05.
- Identify HTTP 409 duplicate responses.
- Retry retryable connection failures and server errors with a bounded retry path.
- Format successful, duplicate and failed outcomes.

**API contract:** `POST /employees`; `GET /employees/{employee_id}`; `GET /health`; `GET /metrics`.

## 04 — AI Policy Assistant

**Entry:** Execute Workflow trigger, with a manual trigger for isolated testing.

**Responsibilities**
- Accept employee ID, department, role, start date and requested access.
- Read Markdown policy files from `/files/policies`.
- Extract policy text and select potentially relevant documents.
- Ask the local Ollama model to classify each requested item and explain the result.
- Require JSON output with recommendations, missing information, security concerns and a manual-review flag.
- Parse and validate the response, including employee ID consistency.
- Fail closed: malformed or uncertain responses must not be treated as safe for automatic provisioning.
- Emit a review payload when human review is required.

**Limitation:** policy retrieval uses simple keyword matching, and structural validation does not independently verify policy reasoning or citations.

## 05 — Policy Review & Provisioning Approval

**Entry:** Policy Review Form; reviewer supplies the numeric pending review ID.

**Responsibilities**
- Retrieve the pending review and associated employee details.
- Display the AI summary, missing information, security concerns and requested access.
- Allow a human reviewer to amend final access and choose Approve or Reject.
- Record reviewer identity, decision, comments, review timestamp and `approved_access`.
- Update onboarding status without overwriting original requested access.
- Invoke Workflow 03 only for approved decisions, passing the final approved access.

**Important:** the form is for local demonstration. Add authentication and reviewer authorisation before exposing it to a wider audience.

## 08 — Retry Handling Test

A minimal manual health-check workflow that calls the mock API `/health` endpoint with n8n retry enabled. It is a focused configuration smoke test; the selective retry paths in Workflow 03 are the more representative integration behaviour.

## 99 — Error Handler

**Entry:** n8n Error Trigger.

**Responsibilities**
- Extract workflow name, execution ID, error message and timestamp.
- Insert an error record into `workflow_error_logs`.
- Prepare a structured alert title/body.

The current exported workflow prepares the alert payload but does not send it to an external notification service.
