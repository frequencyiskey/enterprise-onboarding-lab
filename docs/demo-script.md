# Customer Demonstration Script
## Enterprise Onboarding Automation Platform

**Duration:** 10–15 minutes  
**Environment:** Local Docker Compose deployment  
**Scenario:** Onboarding a fictional employee into an organisation.

## 1. Introduction — Business problem (1 minute)

"Employee onboarding is a process that often crosses multiple business systems and teams.

HR needs to submit accurate employee information, managers need to approve requests, and IT needs to provision the appropriate services and access.

When these activities rely on manual hand-offs, organisations can experience delays, inconsistent information, duplicate requests and limited visibility into failures.

I've built this demonstration to explore how an automation platform can coordinate that process, integrate with downstream services and provide operational visibility."

## 2. Architecture overview (2 minutes)

Show the architecture diagram and explain the main components.

- **n8n:** Orchestrates the onboarding process, validation, approval and API integration.
- **PostgreSQL:** Stores onboarding records and n8n application data.
- **FastAPI:** Simulates an external HR provisioning service.
- **Keycloak:** Provides a local environment for exploring identity-provider concepts.
- **Ollama:** Powers a separate AI policy assistant that reads local policy documents.
- **Prometheus client:** Exposes API request and processing-duration metrics.

Emphasise the separation between workflow orchestration and the downstream API.

"The intention is to model an integration pattern rather than build every enterprise system from scratch. n8n coordinates the business process, while the API represents a separate system with its own responsibilities and behaviour."

## 3. Happy path — Employee onboarding (3 minutes)

**Scenario:** A fictional employee joins the Engineering department.

1. Submit a valid employee onboarding request to the HR intake webhook.
2. Show the webhook response confirming receipt.
3. Open the n8n execution and demonstrate request validation.
4. Show the correlation ID generated for the execution.
5. Show the onboarding record stored in PostgreSQL.
6. Demonstrate the human approval step.
7. Approve the request.
8. Show the execution calling the HR API integration workflow.
9. Demonstrate the successful API response.
10. Show the corresponding FastAPI log entry and correlation ID.

Explain the value:

"The important part here is that this isn't simply a sequence of HTTP requests. The workflow manages the business process, maintains state, handles decisions and passes context between systems."

## 4. Failure path — Duplicate and transient errors (2–3 minutes)

Demonstrate at least one failure scenario.

### Duplicate request

Submit the same employee request again.

Show:
- The existing employee lookup.
- The duplicate response.
- The fact that a second onboarding record is not created.

Explain:

"Idempotency is important in automation because clients and upstream systems may retry requests. We don't want those retries creating duplicate employee records or triggering unnecessary downstream actions."

### Transient API failure

If time permits, demonstrate the retry logic by temporarily making the downstream API unavailable.

Show:
- The failed HTTP request.
- Error classification.
- The bounded retry attempts.
- The final formatted failure response.

Explain:

"Not all errors should be retried. This workflow distinguishes transient connection and server errors from failures that require intervention."

## 5. AI policy assistant (1–2 minutes)

Open the standalone AI Policy Assistant workflow.

Demonstrate:
- Reading local policy documents.
- Retrieving relevant policy context.
- Generating an AI recommendation.
- Validating the response.
- Flagging unsuitable responses for manual review.

Explain:

"I've kept this separate from the core provisioning workflow. The AI assistant can help interpret policy information, but it does not make access decisions or independently grant permissions. This is an important distinction when applying AI to enterprise processes."

## 6. Security and governance (1 minute)

Discuss the security boundaries:

- Credentials and encryption keys are stored locally in environment configuration and excluded from Git.
- Policy documents are mounted read-only into n8n.
- The project uses synthetic employee data.
- AI recommendations are advisory and cannot authorise access.
- Keycloak is running in development mode and is not a production identity integration.

Explain the distinction between authentication and authorisation:

"Authentication establishes who someone is. Authorisation determines what they are allowed to do. A production implementation would need to enforce both at the appropriate system boundaries."

## 7. Operations and observability (1 minute)

Show:
- n8n execution history.
- FastAPI structured logs.
- A correlation ID shared between the workflow and API.
- The `/metrics` endpoint.

Explain:

"Operational visibility matters just as much as the happy path. When something fails, an operator needs to understand what happened, where it happened and whether it recovered."

Point out that Prometheus-compatible metrics are exposed, but a Prometheus server and Grafana dashboard are not currently deployed.

## 8. Trade-offs and production considerations (1–2 minutes)

Be open about the boundaries of the demonstration.

"This is a local proof of concept rather than a production-ready onboarding platform.

I've used mock services to focus on the integration and orchestration challenges. In a real deployment, I'd need to consider identity integration, authentication, authorisation, durable downstream storage, secrets management, monitoring, resilience and disaster recovery.

I'd also want to validate the process against the organisation's existing HR and IT systems, understand their APIs and agree where the source of truth for employee identity and access should sit."

Potential production extensions:
- Microsoft Entra ID integration.
- Durable HR API storage.
- Centralised monitoring and distributed tracing.
- Production-grade authentication and authorisation.
- Automated regression and integration testing.
- Resilient cloud deployment.

## 9. Closing

"The main objective was to explore how an automation platform can coordinate a multi-system business process while remaining observable, resilient and governed.

The project has given me practical experience with workflow orchestration, API integration, data persistence, failure handling, AI-assisted policy guidance and the operational considerations that come with connecting enterprise systems."

---

## Demonstration preparation checklist

- [ ] Docker services are running.
- [ ] n8n is accessible.
- [ ] PostgreSQL is healthy.
- [ ] FastAPI health endpoint responds.
- [ ] Main onboarding workflow is active and tested.
- [ ] A fresh fictional employee payload is ready.
- [ ] Approval path is ready to demonstrate.
- [ ] Duplicate request test is ready.
- [ ] API retry test is ready if time permits.
- [ ] AI Policy Assistant and Ollama are available if demonstrating.
- [ ] FastAPI logs and `/metrics` are accessible.
- [ ] No real employee data or credentials are visible.