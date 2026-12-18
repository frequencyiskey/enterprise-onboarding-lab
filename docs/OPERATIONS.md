# Operations and Local Development

## Start and inspect

```bash
docker compose up -d
docker compose ps
```

Useful local endpoints:

- n8n: `http://localhost:5678`
- Mock HR API health: `http://localhost:8000/health`
- Mock HR API metrics: `http://localhost:8000/metrics`
- FastAPI interactive docs: `http://localhost:8000/docs`

## Logs

```bash
docker compose logs -f n8n
docker compose logs -f hr-api
docker compose logs -f postgres
```

## Database inspection

```bash
docker compose exec postgres psql -U n8n -d n8n
```

Example audit query:

```sql
SELECT
    o.employee_id,
    o.requested_access AS originally_requested,
    pr.approved_access AS finally_approved,
    pr.review_status,
    pr.reviewer_decision,
    pr.reviewed_by,
    pr.reviewed_at
FROM onboarding_requests o
JOIN onboarding_policy_reviews pr
    ON pr.employee_id = o.employee_id
ORDER BY pr.created_at DESC;
```

## Workflow imports and exports

The `n8n-workflows/` directory contains the exported workflow JSON. To update an export, download the current workflow from n8n and replace the corresponding file. Review diffs before committing.

Credentials are managed in n8n and are not included as usable secrets in these exports. Reconfigure credentials when importing into another instance.

## Persistence and backup cautions

- Do not run `docker compose down -v` unless you intentionally want to remove named volumes.
- Keep `.env` out of version control.
- Preserve `N8N_ENCRYPTION_KEY` when restoring an existing n8n database; encrypted credentials depend on it.
- The mock API employee dictionary is in-memory, so API-created employee records are not durable across container restarts.
- PostgreSQL and n8n state use Docker volumes in the local Compose setup.

## Before sharing the project

- Confirm `.env` and any local secrets are ignored by Git.
- Check workflow exports for credential values, internal URLs or personal data.
- Use synthetic records only.
- Explain that forms are unauthenticated local demo interfaces unless authentication has been added.
- State clearly that no real identity provider is provisioned.
