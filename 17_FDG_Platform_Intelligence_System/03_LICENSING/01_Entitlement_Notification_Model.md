# Entitlement and Renewal Notification Model

## State separation

Keep these independent:
- Internet connectivity
- subscription entitlement
- synchronization state
- protection/backup state

## Entitlement

```text
FDG License Authority
        ↓ signed entitlement
FDG Edge
        ↓
local verification
```

The entitlement should contain only the minimum data required for safe offline verification, such as tenant identity, subscription state, expiration, enabled modules, and offline validity parameters.

## Renewal communication

Use polite service language:

- 7 days — Friendly Reminder
- 3 days — Renewal Reminder
- 1 day — Final Renewal Reminder
- Expiration — Subscription Expired / service restriction notice

Candidate channels:
- dashboard
- administrative dashboard
- email

Exact grace period and restricted-mode behavior require validation.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[17_FDG_Platform_Intelligence_System/00_FPI_Home|00 FPI Home]] → this document

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- The client's contract states what restricted mode does and how the client exports its own data, cleared under [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] (R7, R8). Recommended default, for the founder to confirm: a lapsed subscription can stop new work but never blocks the client's export of its own records.
