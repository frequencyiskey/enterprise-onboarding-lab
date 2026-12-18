# System Architecture

## 1. Overview

The Enterprise Onboarding Automation Platform is a locally hosted demonstration of an automated employee onboarding process.

The architecture uses n8n as the orchestration layer, PostgreSQL for persistent workflow and onboarding data, and a Python/FastAPI service to simulate integration with an external HR system.

Supporting components include Keycloak for identity-provider exploration and a standalone AI Policy Assistant for policy-based recommendations.

The platform is deployed using Docker Compose.

## 2. Component architecture

| Component | Technology | Responsibility |
|---|---|---|
| Workflow orchestration | n8n | Coordinates intake, validation, approval, API calls and error handling |
| Database | PostgreSQL 16 | Stores n8n data and onboarding records |
| Mock HR service | Python / FastAPI | Simulates an external employee provisioning API |
| Identity provider | Keycloak | Provides a local environment for identity and access-management exploration |
| AI policy assistant | Ollama and n8n LangChain | Produces policy-based recommendations from local policy documents |
| Metrics | Prometheus Python client | Exposes API request and processing-duration metrics |
| Infrastructure | Docker Compose | Runs the local services and manages persistent volumes |

## 3. Main onboarding data flow

The primary onboarding process is driven by `02 - HR Intake Webhook`.

1. **Request intake:** An external client submits an employee onboarding request to the n8n webhook.
2. **Correlation ID:** n8n generates a correlation ID to associate the workflow execution with downstream API activity.
3. **Validation:** Required employee fields are checked before processing continues.
4. **Idempotency check:** PostgreSQL is queried to determine whether an employee request already exists.
5. **Persistence:** New requests are inserted into the onboarding database.
6. **Approval:** The workflow waits for a human approval or rejection decision.
7. **Decision handling:** Rejected requests have their status updated. Approved requests proceed to the API integration workflow.
8. **Provisioning simulation:** `03 - HR API Integration` sends the employee information to the FastAPI service.
9. **Response handling:** Successful responses, duplicate records and API failures are handled separately.
10. **Operational visibility:** n8n execution history, FastAPI logs and Prometheus metrics provide visibility into processing.

## 4. API integration and resilience

The HR API integration is implemented as a separate n8n sub-workflow.

The main onboarding workflow passes employee details and the correlation ID to the integration workflow.

The integration workflow sends an HTTP POST request to:

`http://hr-api:8000/employees`

The FastAPI service simulates an external system by accepting employee records and returning appropriate responses.

The integration handles:

- Successful employee creation.
- Duplicate employee responses.
- Non-retryable API errors.
- Transient connection and server errors.
- Bounded retries with a wait between attempts.
- Final failure formatting when retry attempts are exhausted.

The retry strategy is deliberately selective. Retrying every failure could waste resources or repeat requests that cannot succeed without correcting the input.

## 5. Data persistence

PostgreSQL is used for both n8n's internal database and the onboarding application records.

The `onboarding_requests` table stores employee request information and processing status.

A unique constraint on `employee_id` provides a database-level safeguard against duplicate records.

Docker named volumes persist PostgreSQL data and n8n application data across container restarts.

The mock FastAPI service currently stores provisioned employees in memory. Its records are therefore lost when the service container restarts.

## 6. AI policy assistance

The AI Policy Assistant is implemented as a separate workflow: `04 - AI Policy Assistant`.

It reads local Markdown policy documents mounted into the n8n container and uses an Ollama language model to generate policy-based recommendations.

The workflow includes policy retrieval, response validation and a manual-review path.

The AI assistant is not currently an integrated stage of the primary onboarding workflow.

AI output is advisory. It must not independently authorise access, override approval decisions or trigger provisioning.

## 7. Identity and access management

Keycloak is included as a local identity-provider environment for exploring identity and access-management concepts.

It runs independently from the primary onboarding workflow.

The current implementation does not represent a completed production identity lifecycle integration. In particular, Keycloak is not an Entra ID integration and is not currently responsible for creating or managing employee accounts through the onboarding process.

## 8. Observability

The platform uses several complementary sources of operational information.

| Mechanism | Information provided |
|---|---|
| n8n execution history | Workflow execution status, node-level outcomes and errors |
| Correlation IDs | Links n8n execution activity with downstream API logs |
| FastAPI structured logs | Request context, employee identifier, action and outcome |
| Prometheus metrics | Request counts by endpoint, method and status, plus processing duration |

The FastAPI service exposes metrics at `/metrics`.

The request counter distinguishes successful requests, duplicate responses and failed requests by HTTP status code.

The request-duration histogram records processing time for API endpoints.

Metrics use route templates rather than individual employee IDs to avoid unnecessarily high-cardinality labels.

A Prometheus server and Grafana dashboard are not currently deployed.

## 9. Deployment architecture

The local environment is managed using Docker Compose.

| Service | Container access | Host access |
|---|---|---|
| PostgreSQL | `postgres:5432` | Not published |
| n8n | `n8n:5678` | `localhost:5678` |
| FastAPI | `hr-api:8000` | `localhost:8000` |
| Keycloak | `keycloak:8080` | `localhost:8080` |

n8n waits for PostgreSQL's health check before starting.

The policy directory is mounted into n8n as read-only.

Persistent named volumes are configured for PostgreSQL and n8n.

## 10. Production considerations

The current architecture is intended for learning and demonstration. A production implementation would require further engineering, including:

- Production-grade authentication and authorisation.
- Integration with an enterprise identity provider such as Microsoft Entra ID.
- Durable storage and lifecycle management for provisioned employee records.
- Secure secrets management and controlled credential rotation.
- Pinned and regularly updated container image versions.
- Centralised monitoring, alerting and log aggregation.
- Backup, restore and disaster recovery procedures.
- Appropriate data retention, privacy and audit controls.
- Deployment into a resilient and appropriately secured hosting environment.

The current implementation provides a foundation for exploring these requirements, but does not claim to fulfil them.