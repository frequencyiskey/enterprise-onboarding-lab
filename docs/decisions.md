# Architecture Decisions and Technical Trade-offs

This document records the principal technical decisions made during development of the Enterprise Onboarding Automation Platform, including the reasoning, benefits and limitations of each approach.

## 1. n8n as the orchestration layer

**Decision:** Use n8n to coordinate onboarding workflows rather than implement the entire process in a custom application.

**Rationale:**
- Visual workflows make business processes easier to understand and communicate.
- Native integrations reduce the amount of custom integration code required.
- Workflow execution history provides visibility into individual processing steps.
- Separate workflows allow functionality to be reused and maintained independently.

**Trade-offs:**
- Complex workflows can become difficult to maintain without clear naming, structure and documentation.
- Workflow behaviour depends on node configuration and execution semantics.
- Version control and automated testing require exported workflow definitions and additional tooling.

## 2. PostgreSQL for persistence

**Decision:** Use PostgreSQL as the persistent database for n8n and onboarding records.

**Rationale:**
- Provides reliable relational storage.
- Supports constraints and queries needed for duplicate detection and request management.
- Is widely used in enterprise environments.
- Docker volumes provide persistence across container restarts.

**Trade-offs:**
- Database schema and connection management introduce operational responsibilities.
- The current implementation shares one PostgreSQL service between n8n and onboarding records.
- Production deployments would benefit from clearly separated database ownership, access permissions and backup policies.

## 3. FastAPI as a mock enterprise service

**Decision:** Build a separate Python/FastAPI service to represent an external HR or provisioning API.

**Rationale:**
- Demonstrates integration between independently operated systems.
- Provides control over API responses and failure scenarios.
- Allows HTTP status handling, retries and correlation IDs to be tested without access to a real enterprise platform.
- Python provides a straightforward way to extend the service with additional endpoints and tests.

**Trade-offs:**
- Employee records are currently held in memory and are lost when the service restarts.
- The service does not reproduce the complexity or security requirements of a production HR platform.
- A production implementation would require durable storage, authentication, authorisation and stronger operational controls.

## 4. Idempotency and duplicate handling

**Decision:** Check for existing employee records before inserting new onboarding requests, supported by a unique database constraint on `employee_id`.

**Rationale:**
- Prevents repeated submissions from creating duplicate onboarding records.
- Makes webhook processing safer when clients retry requests.
- Provides a clear response when an employee has already been submitted.

**Trade-offs:**
- A lookup followed by an insert must be supported by database-level constraints because concurrent requests can still race.
- Employee identifiers must be consistently defined and managed across connected systems.
- Production APIs would normally use an explicit idempotency-key strategy for broader request-level protection.

## 5. Selective retries

**Decision:** Implement bounded retries for transient connection and server errors rather than retrying every failed API request.

**Rationale:**
- Temporary service interruptions may resolve without human intervention.
- Retrying invalid requests is unlikely to help.
- Limiting attempts prevents uncontrolled retry loops.
- Waiting between attempts reduces pressure on an unavailable downstream service.

**Trade-offs:**
- A fixed delay is simpler but less sophisticated than exponential backoff with jitter.
- The current approach does not implement a dead-letter queue.
- Retrying operations safely requires downstream idempotency or a clear understanding of whether an operation may already have succeeded.

## 6. Correlation IDs and observability

**Decision:** Generate a correlation ID in the onboarding workflow and propagate it to the FastAPI service.

**Rationale:**
- Allows activity across separate services to be associated with one onboarding execution.
- Makes troubleshooting easier than relying on timestamps alone.
- Provides a foundation for distributed tracing.

**Trade-offs:**
- The current implementation uses correlation IDs in workflow data and API logs rather than a full distributed tracing platform.
- Prometheus metrics provide aggregate operational information, not request-level traces.
- A production implementation could extend this with OpenTelemetry and centralised log aggregation.

## 7. AI-assisted policy recommendations

**Decision:** Implement policy assistance as a separate workflow using local policy documents and an Ollama language model.

**Rationale:**
- Demonstrates how AI can help interpret internal documentation.
- Keeps policy guidance separate from the core onboarding transaction.
- Allows AI output to be validated and flagged for manual review.
- Avoids making access decisions dependent on an unverified model response.

**Trade-offs:**
- Language models can produce inaccurate or incomplete recommendations.
- Policy retrieval and response validation require ongoing evaluation.
- The workflow is currently standalone rather than integrated into the main onboarding process.
- AI recommendations must remain advisory and subject to appropriate human and policy controls.

## 8. Docker Compose for local deployment

**Decision:** Use Docker Compose to run the application components locally.

**Rationale:**
- Provides a consistent way to start and manage multiple services.
- Makes service-to-service communication straightforward.
- Reduces the setup effort compared with configuring each component independently.
- Makes the project easier to reproduce and demonstrate.

**Trade-offs:**
- The current setup is not a highly available or production deployment.
- Container images use `latest` tags for n8n and Keycloak, so builds are not fully reproducible.
- Production environments would require stronger orchestration, security, secrets management and operational controls.

## 9. Scope and implementation boundaries

**Decision:** Use simulated enterprise services and synthetic employee information rather than connecting to real HR or identity platforms.

**Rationale:**
- Allows the project to be developed and demonstrated independently.
- Avoids exposing personal data or requiring production credentials.
- Provides control over test scenarios and failure conditions.
- Keeps the focus on integration architecture and workflow design.

**Trade-offs:**
- Mock services do not reproduce all the behaviours of real enterprise systems.
- Keycloak provides identity-provider experience but does not constitute an Entra ID integration.
- The project demonstrates foundational concepts rather than production-scale enterprise operations.

## 10. Future improvements

Potential areas for further development include:

- Persistent storage for mock HR API employee records.
- Automated API tests and workflow regression testing.
- Integration with a real identity provider in a controlled test tenant.
- OpenTelemetry-based distributed tracing.
- Prometheus and Grafana deployment with alerting.
- Exponential backoff and jitter for retry handling.
- Stronger authentication and authorisation across service boundaries.
- Container image pinning and dependency management.