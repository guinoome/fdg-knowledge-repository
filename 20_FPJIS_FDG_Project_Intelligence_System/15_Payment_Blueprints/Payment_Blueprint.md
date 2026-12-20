# Payment Blueprint

## Objective

Prefer payment flows that minimize unnecessary intermediary fees and payment-processing burden while remaining technically and legally appropriate.

Preferred direction:
USER
→ DIRECT PAYMENT
→ PAYMENT REFERENCE / TRANSACTION DATA
→ VALIDATION
→ VERIFIED
→ ENTITLEMENT ACTIVATED

Supported candidate methods:
- GCash
- QR
- Bank Transfer
- Cards
- E-wallets
- Other

## Payment Capability Matrix

For each method evaluate:
- direct-to-owner availability
- API availability
- webhook availability
- transaction reference
- automated verification
- manual verification fallback
- fees
- settlement
- refunds
- regional availability
- legal/compliance requirements

Never promise live validation unless the payment method provides a reliable verification mechanism.

## Architecture

Projects should communicate with a payment abstraction layer rather than hard-code provider-specific logic throughout the product.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[20_FPJIS_FDG_Project_Intelligence_System/README|README]] → this document

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- Payments run only through a licensed provider or the merchant's own provider account. FDG does not hold, pool or pay out other people's money itself: that can make FDG an operator of a payment system that must register with the BSP (R7; RA 11127 §10). E-wallet, marketplace, multi-party, receipt and invoice flows need an FLIS, BSP and BIR check first (check-first areas, FLIS-1002 §4).
