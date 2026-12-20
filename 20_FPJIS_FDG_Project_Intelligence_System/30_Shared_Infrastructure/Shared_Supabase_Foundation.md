# Shared FDG Supabase Foundation

## Objective

Provide a cost-conscious shared backend option for multiple FDG projects where technically and operationally appropriate.

Default concept:

FDG Shared Supabase
├── Project A — isolated data boundary
├── Project B — isolated data boundary
├── Project C — isolated data boundary
└── Future projects — isolated data boundary

Required principles:
- strict project identifiers
- project-level data isolation
- authorization boundaries
- storage boundaries
- API boundaries
- auditability
- backup/recovery
- migration capability

This is an infrastructure strategy, not a permanent vendor dependency.

A project may later move to:
- separate Supabase project
- another backend
- self-hosted infrastructure
- another cloud architecture

without changing the FPJIS blueprint methodology.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[20_FPJIS_FDG_Project_Intelligence_System/README|README]] → this document

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- Before a client's data goes on shared infrastructure, confirm that the client contract or NDA allows it, and check data location and the processor's terms with FLIS; otherwise use a separate project (R3, R8).
