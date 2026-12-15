# Engineering Access Policy

**Policy ID:** POL-ENG-002  
**Version:** 1.0  
**Status:** Fictional training policy  
**Owner:** Engineering Operations

## Purpose
Describe typical tools requested by employees in the Engineering department.

## Standard engineering tools
For an Engineering employee, the following may be requested as part of normal onboarding:
- Source-code hosting account with access limited to the employee's assigned team.
- Engineering issue tracker and documentation workspace.
- Development environment and approved code editor.
- Access to non-production development and test environments, where relevant to the role.

These are normal requests, not automatic grants.

## Approval rules
- The line manager must confirm the employee's team and business need.
- Access to a specific source-code repository requires approval from that repository's owner or delegated team lead.
- Production environment access is not standard onboarding access and requires a separate, documented approval.
- Elevated permissions, deployment rights, and secrets-management access require explicit approval from the relevant system owner.

## Security review
Security review is required before granting:
- Production access.
- Privileged deployment permissions.
- Access to production secrets or signing keys.
- Access to systems containing restricted customer or employee data.

## Notes for the onboarding assistant
Do not infer repository names, environments, or permission levels from a job title alone. If the team, repository owner, or business justification is missing, identify the missing information and recommend human review.
