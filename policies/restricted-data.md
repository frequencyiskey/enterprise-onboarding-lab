# Restricted Data Access Policy

**Policy ID:** POL-SEC-004  
**Version:** 1.0  
**Status:** Fictional training policy  
**Owner:** Information Security

## Purpose
Set the minimum review requirements for access to restricted information and high-impact systems.

## Restricted information
For this fictional lab, restricted information includes:
- Sensitive personal information about employees or customers.
- Payroll and compensation records.
- Authentication secrets, API keys, private keys, and recovery credentials.
- Production customer data and regulated business records.

## Approval rules
- A documented business purpose is required.
- The employee's line manager must approve the business need.
- The relevant data or system owner must approve the specific access.
- Access must be limited to the minimum permissions required.
- Access must have an identified owner and a review date.

## Mandatory security review
Security review is mandatory before access is granted to:
- Restricted personal, customer, payroll, or compensation data.
- Production databases or production data exports.
- Secrets stores, privileged credentials, or security administration tools.
- Systems that can change payment, identity, or access-control settings.

## Prohibited assumptions
- A job title does not establish a need to access restricted data.
- A manager's approval does not replace system-owner or security approval.
- An AI recommendation is not an approval.
- If no policy passage supports a request, its status is **unknown — escalate for human review**.

## Notes for the onboarding assistant
Never approve, provision, or imply that access has been granted. Summarise the relevant policy, identify missing approvals, and route uncertainty to a human reviewer.
