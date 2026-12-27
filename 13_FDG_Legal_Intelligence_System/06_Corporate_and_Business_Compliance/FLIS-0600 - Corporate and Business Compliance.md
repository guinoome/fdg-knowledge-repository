---
acronym: FLIS
date: 2026-08-29
repository_folder: 13_FDG_INTELLIGENCE_SYSTEMS
status: Initial Authoritative Baseline
system: FDG Legal Intelligence System
version: 1.0
---

# FLIS-0600 - Corporate and Business Compliance

## Purpose

Track legal and regulatory obligations associated with FDG entities and
business activities.

## Coverage

Registrations, permits, licenses, renewals, statutory filings, operating
authorities, regulated activities, business-name/trademark interfaces,
and compliance evidence.

## Register Pattern

Requirement \| Entity \| Authority \| Frequency \| Due Date \| Owner \|
Evidence \| Status \| Risk \| Review Trigger.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[13_FDG_Legal_Intelligence_System/README|README]] → this document


## Applied Regulatory Capability

Entity-, branch-, facility- and project-level permits and recurring regulatory obligations may be operationalized through [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1500 - FDG Regulatory Compliance Intelligence Module|FRCIM]].

The normalized permit/obligation catalog is [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1504 - Philippine Permit and Obligation Catalog|FLIS-RCIM-1504]], while the existing Compliance Obligation Register remains reusable rather than duplicated.

## Founder video memory: legal launch gate and evidence-linked one-page visuals (2026-10-25)

- **Commercial/privacy/paid-client project:** consult [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602 Digital Product Legal and Consumer Trust Gate]]; collect accurate business identity, privacy/consent, terms, refunds, supported claims, SDK/data minimization, accessibility/IP and actual legal/technical evidence. Missing critical evidence means `FLIS_COMMERCIAL_RELEASE_BLOCKED` for public commercial release; developer-generated policies alone do not count. Conditional scope must be assessed, not blind legal pages.
- **Complex explanation/chart/UI presentation project:** consult [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/10_FDG_ELI5_Evidence_Linked_Visual_Explanation_Skill|FPIS-UX-0010 FDG ELI5 Evidence-Linked Visual Explanations]]; use the original `fdg-eli5-evidence-visual` routing skill for one-page sourced visual summaries when appropriate, preserving complete data, accurate math, original assets, alternative accessible descriptions and domain review. Do not assume the social-video `/eli5` is an installed official plugin.
- Both video-derived ideas are in **durable FDG repository knowledge**, not a claim about account-level ChatGPT Memory or actual workstation deployment; align with FPJIS, FLIS, FPIS, FSIS and relevant project gates.

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- BIR invoicing and POS rules, BSP rules on payments and e-money, SEC rules on securities offers, and the law on recording calls each need a named FLIS register entry before a feature that touches them is built. Until those entries exist, FLIS-1002 §4 lists them as check-first areas.

## Business names — 2026-12-28

Status: PROPOSED working note. No lawyer has reviewed it. Nothing else in this document changed.

| Rule | Source |
|---|---|
| A person may trade under their true name without registering it. Any other name is registered first, before it goes on a receipt, a contract or another business paper. | Act No. 3883 §1 |
| Breach carries a fine of ₱50 to ₱200, or 20 days to three months in prison, or both. The DTI may also bring an administrative case. | Act No. 3883 §4; DTI order, Rules X and XII |
| A business name is any name used in connection with a business, other than the owner's true name. FDG therefore treats websites, apps, proposals and quotations as covered. | DTI order, Rule I §4.5; the second sentence is FDG's reading |
| The DTI registers names of natural persons in business. Partnerships and corporations register with the SEC. | DTI order, Rule II §1; RA 863 §2 |
| The DTI refuses names made only of generic words, names already registered as a trade name, trademark or business name, and misleading names. | DTI order, Rule IV §3 |
| The area chosen (barangay, city or municipality, region, or national) is where the business may have offices. It does not limit where it may do business. The name is checked against names in that area and names with national scope. | DTI order, Rule V §1 |
| A registration lasts five years. The sign and the certificate are displayed at the place of business. | DTI order, Rule VIII §§3–4 |

**How to use this.** Before an FDG product, site or document carries a business name, record its DTI or SEC number in the [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-TPL-0601 - Compliance Obligation Register|Compliance Obligation Register]]. Until there is a number, use the owner's true name. A name that offers engineering also meets the limits on firms in [[13_FDG_Legal_Intelligence_System/08_Engineering_and_Professional_Liability/FLIS-0800 - Engineering and Professional Liability|FLIS-0800]].

**Sources, read 2026-12-28.** Act No. 3883: https://lawphil.net/statutes/acts/act1931/act_3883_1931.html. RA 863: https://lawphil.net/statutes/repacts/ra1953/ra_863_1953.html. The DTI order is Department Administrative Order 18-07, series of 2018, read at https://dev.lawyerly.ph/laws/91543, a private site, because the Supreme Court E-Library copy did not open. The DTI has announced that it is revising this order: https://dti.gov.ph/advisories/amendment-irr-business-name-act. Check the DTI's current text before relying on it.
