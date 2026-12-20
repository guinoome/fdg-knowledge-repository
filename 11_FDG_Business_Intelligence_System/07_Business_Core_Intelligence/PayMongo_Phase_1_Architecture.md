# PayMongo Phase 1 Architecture

PayMongo is the initial payment execution provider, not the owner of FBIS business logic.

FDG Platform → FBIS → Payment Provider Abstraction → PayMongo Adapter → PayMongo → Provider Event/Webhook → FBIS Validation → Fulfillment.

Validate transaction identifier, order identifier, amount, currency, payment status, provider context, event authenticity, event uniqueness/idempotency, and expected transaction state. Credentials and secrets do not belong in the Knowledge Repository.

---

## FBIS Connectivity
- System: [[11_FDG_Business_Intelligence_System_Master_Index]]
- Domain: [[07_Business_Core_Intelligence/07_Business_Core_Intelligence_Master_Index|07_Business_Core_Intelligence_Master_Index]]

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[11_FDG_Business_Intelligence_System/07_Business_Core_Intelligence/07_Business_Core_Intelligence_Master_Index|07 Business Core Intelligence Master Index]] → this document


---

## 2026-09-30 wikilink navigation update

The original references above remain as historical text. The following observed current paths resolve the listed system-relative or archived/current basename ambiguities at review commit `392c1e29a78f91f9824096ce3552e3ad990e72e2`. These are navigation corrections, not new approval claims.

- `11_FDG_Business_Intelligence_System_Master_Index` → [[11_FDG_Business_Intelligence_System/11_FDG_Business_Intelligence_System_Master_Index|11_FDG_Business_Intelligence_System_Master_Index]]
- `07_Business_Core_Intelligence/07_Business_Core_Intelligence_Master_Index` → [[11_FDG_Business_Intelligence_System/07_Business_Core_Intelligence/07_Business_Core_Intelligence_Master_Index|07_Business_Core_Intelligence_Master_Index]]

Evidence and remaining candidates: [[docs/audits/2026-09-30-architecture-critical-review/FDG_ARCHITECTURE_CRITICAL_REVIEW|architecture-critical review]].

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- Money moves only through PayMongo's own flow. If the platform ever collects money for clients or other sellers, FDG does not hold, pool or pay out their funds itself: that can make FDG an operator of a payment system that must register with the BSP (RA 11127 §10). Use the provider's own product for that, after an FLIS and BSP check (R7).
- Before live payments, the invoice or receipt each payment needs under BIR rules, and the refund terms, clear [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] (check-first areas, FLIS-1002 §4).
