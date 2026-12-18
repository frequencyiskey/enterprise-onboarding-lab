# Enterprise Employee Onboarding & IT Provisioning Platform

A local, portfolio-grade demonstration of an enterprise onboarding workflow built with **n8n, PostgreSQL, FastAPI, Docker Compose and a local Ollama model**.

The project demonstrates how a multi-stage business process can combine request validation, manager approval, policy-aware AI assessment, human decision-making, API integration, audit records, duplicate protection and error handling.

> **Demonstration environment only.** The HR API is a mock service, employee data is synthetic, and no real identity-provider or production account provisioning is performed.

## Business problem

Employee onboarding crosses HR, line management, security and IT. Requests can be incomplete, duplicate or inconsistent with access policies. This project models a controlled workflow that records the original request, assesses it against policy, requires a human decision where appropriate, and sends only the human-approved access value to a mock HR API.

## Architecture

```mermaid
flowchart TD
    A[HR intake webhook] --> B[Validate request]
    B --> C{Valid and new?}
    C -- No --> D[Return validation or duplicate response]
    C -- Yes --> E[Persist onboarding request]
    E --> F[Manager approval form]
    F --> G{Manager decision}
    G -- Reject --> H[Record rejection]
    G -- Approve --> I[Update request and verify DB update]
    I --> J{Update successful?}
    J -- No --> K[Stop and error]
    J -- Yes --> L[AI policy assistant]
    L --> M{Safe to proceed?}
    M -- Yes --> N[Mock HR API]
    M -- No --> O[Save pending policy review]
    O --> P[Human policy review form]
    P --> Q[Save reviewer decision and approved access]
    Q --> R{Approved?}
    R -- Yes --> N
    R -- No --> S[End without provisioning]
    N --> T[Return provisioning result]
```

## Technology

- **n8n** — workflow orchestration, forms, routing and API calls.
- **PostgreSQL** — onboarding requests, policy-review decisions and error records.
- **FastAPI / Pydantic** — mock HR API with request validation and duplicate protection.
- **Ollama** — local language model used for policy assessment.
- **Docker Compose** — local service orchestration.
- **Prometheus client** — API request counters and latency histogram exposed at `/metrics`.
- **GitHub Actions** — automated Python validation/compile checks.

## Repository layout

```text
.
├── .github/workflows/       # CI workflow
├── docs/                    # Project documentation
├── n8n-workflows/           # Exported n8n workflow JSON
├── policies/                # Markdown access-policy source documents
├── services/hr-api/         # FastAPI mock HR service
├── docker-compose.yml
├── .env.example
└── README.md
```

The exact local repository may contain additional files. Keep secrets in `.env`; commit only `.env.example` with placeholder values.

## Workflow catalogue

| Workflow | Responsibility |
|---|---|
| `02 - HR Intake Webhook` | Validates intake, checks duplicates, stores the request, gathers manager approval, verifies the database update, and routes to AI assessment. |
| `03 - HR API Integration` | Accepts employee details from a workflow or manual test, calls the mock HR API, handles duplicates and selectively retries retryable failures. |
| `04 - AI Policy Assistant` | Retrieves local policy documents, builds employee/request context, asks the local model for a structured assessment, validates the response and flags uncertainty for human review. |
| `05 - Policy Review & Provisioning Approval` | Retrieves a pending review, presents the AI assessment to a human reviewer, records the decision and approved access, and invokes the HR API integration only on approval. |
| `08 - Retry Handling Test` | Small manual health-check workflow used to verify n8n HTTP retry configuration. |
| `99 - Error Handler` | Captures workflow errors, extracts execution details, persists an error log and prepares an alert payload. |

## Data and control principles

1. **Validate before processing.** Required employee fields are checked before a request is accepted.
2. **Protect against duplicates.** Employee ID is used as the idempotency key at intake and by the mock API.
3. **Keep approval stages distinct.** Manager approval is not the same as policy approval.
4. **AI recommends; humans decide.** The model does not grant or provision access.
5. **Fail closed on uncertainty.** Invalid AI output, missing information or policy concerns route to human review rather than automatic provisioning.
6. **Preserve the audit distinction.** `onboarding_requests.requested_access` stores the original manager request; `onboarding_policy_reviews.approved_access` stores the final human-approved access.
7. **Verify database writes.** Workflow 02 checks whether the approval update actually matched a row and stops on a zero-row update.
8. **Trace requests.** A correlation ID is passed to the API and included in application logs.

## Local setup

The project is designed to run locally using Docker Compose.

1. Copy `.env.example` to `.env`.
2. Populate local passwords and the n8n encryption key. Never commit `.env`.
3. Start services with `docker compose up -d`.
4. Confirm containers are healthy with `docker compose ps`.
5. Open n8n at `http://localhost:5678`.
6. Confirm the mock API health endpoint at `http://localhost:8000/health`.
7. Confirm API metrics at `http://localhost:8000/metrics`.
8. Import workflow JSON from `n8n-workflows/` if setting up a fresh n8n instance.
9. Configure the required PostgreSQL and Ollama credentials in n8n, and verify the policy directory is mounted at `/files/policies`.

Do not use `docker compose down -v` for routine restarts: it removes named volumes and can destroy local database and n8n state. Preserve the configured n8n encryption key when restoring an existing n8n database.

## Security and scope

- Use synthetic employee data only.
- Keep `.env`, credentials and API secrets out of Git.
- The review forms are intended for local demonstration; configure authentication and authorisation before exposing them beyond a trusted environment.
- The mock API stores employees in memory and loses those records when its container restarts.
- Keycloak is included in the local environment but is not integrated into the provisioning flow.
- The project does not connect to Microsoft Entra ID, Active Directory or a real HRIS.
- The AI assessment is advisory. JSON/schema validation does not prove that every policy interpretation is semantically correct.

## Validation performed

The project has been exercised through the following scenarios:

- Valid intake and required-field validation.
- Duplicate employee intake protection.
- Manager approval and rejection routing.
- AI policy retrieval and structured response validation.
- Human policy review with a narrower approved-access decision.
- Verification that the original request and final approved access remain separately recorded.
- Successful mock HR API provisioning with approved access.
- Duplicate API response handling.
- Retry behaviour for a simulated API connection failure.
- Central error logging workflow.
- Zero-row PostgreSQL update safeguard: success and failure branches.
- PostgreSQL and n8n persistence after a Docker Compose restart.
- GitHub Actions CI passing for the Python validation/compile checks.

See [Test Results](docs/TEST-RESULTS.md) for the recorded scenarios and expected outcomes.

## Future enhancements

- Add authenticated reviewer identity and role-based access to review forms.
- Add notifications for policy reviews and workflow failures.
- Improve policy retrieval beyond simple keyword matching.
- Add stronger semantic validation and policy citation verification.
- Persist mock API employee records in PostgreSQL.
- Integrate a real identity provider in a properly isolated test tenant.
- Expand automated integration tests for retries and negative paths.
- Add operational dashboards if the project needs ongoing monitoring.

## Portfolio positioning

This project demonstrates practical workflow automation and enterprise integration skills: requirements translation, API contracts, data validation, idempotency, approval orchestration, AI guardrails, auditability, retry design, observability fundamentals and technical documentation.
