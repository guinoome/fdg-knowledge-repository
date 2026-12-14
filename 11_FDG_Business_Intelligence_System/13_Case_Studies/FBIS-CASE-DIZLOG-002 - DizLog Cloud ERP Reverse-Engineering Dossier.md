---
document_id: FBIS-CASE-DIZLOG-002
title: DizLog Cloud ERP Reverse-Engineering Dossier
status: Research evidence; not an FDG standard; not build authorization
classification: External product benchmark (public-information reverse engineering)
owner: FBIS Business Intelligence (case studies); consumers FPJIS hospitality blueprints, FDG Business Platform, FBIS Common Business Core
created: 2026-12-14
capture_date: 2026-12-14
extends: FBIS-CASE-DIZLOG-001
source_scope: Public pages of www.dizlog.com (rendered in a browser), its public sitemap and public API documentation page
change_policy: Additive only; FBIS-CASE-DIZLOG-001 is preserved unchanged except for a dated pointer
---

# FBIS-CASE-DIZLOG-002 — DizLog Cloud ERP Reverse-Engineering Dossier

> **Plain-language summary.** DizLog is a cloud ERP sold in the Philippines (and four other countries) as separately priced modules — point of sale, inventory, accounting, HR and payroll, hotel property management, warehouse management, construction project costing — that all post into one shared ledger and stock record. Its distinctive design is that **one transaction (a sale, a bill, a stock move, a payroll run) is entered once and flows through "posting rules" into stock, accounting and reports.** [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-DIZLOG-001 - DizLog Business Platform Reference|FBIS-CASE-DIZLOG-001]] captured that lesson at a high level in 2026-10; this dossier adds the current detail needed to plan real projects.

## 1. Purpose and status

Preserve a detailed, evidence-labelled picture of DizLog's product, packaging, integrations, API and construction and hospitality verticals, so FDG can reuse **patterns** in projects that follow FBPOIS. It is not an FDG standard and authorizes nothing. The earlier case study's rule stands: **do not build a screen-by-screen clone.**

Evidence labels: **[observed]** visible on a public page; **[inferred]** reasoned from observed facts; **[unknown]** not visible without an account or demo. Vendor statements are claims, not verified performance. Format follows [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0008 - SurgePV Benchmark and Evidence Register|FEIS-SOLAR-0008]].

## 2. Capture method and limits

- **Public information only.** No account, no demo sign-up (the free demo needs a signup, so it was **not** entered), no login, no traffic interception, no decompilation. `robots.txt` was not blocking. About 14 pages rendered in a browser on 2026-12-14 (the site is a client-rendered React application, so plain HTML is an empty shell).
- **Read:** home, pricing, AI, POS, inventory, WMS, HR and payroll, accounting, hospitality, construction, API, integrations, why-DizLog; the 72-URL sitemap for structure.
- **Not captured:** the product itself; collapsed FAQ answers (most pages); the five ERP comparison pages (Odoo, NetSuite, Business Central, SAP Business One, Acumatica); F&B, distribution, retail and healthcare vertical pages; customer stories; the 9-page help-center section; the API reference docs.
- **Link rot found:** the earlier case study cites `https://helpcenter.dizlog.com/en/`, which returned **HTTP 404 on 2026-12-14**; `https://web.dizlog.com/demo` is the signup-gated demo.
- **Site map [observed: sitemap, 72 URLs]:** products (7), industries, compare (6), get-help (9), integrations (19), pricing (2), plus module pages `/pos /inventory /wms /hr-payroll /accounting /fnb /distribution /hospitality /construction /retail /services /api /ai`, and a Malaysia payroll page `/my/hr-payroll`.

## 3. Product at a glance

| Item | Finding | Label |
|---|---|---|
| Positioning | "Connected cloud ERP" for multi-location teams; Philippine operations first | observed |
| Reach claim | "2,000+ businesses in 5 countries"; "typically live in 2 weeks" | vendor claim |
| Countries on pricing | Philippines (PHP), Malaysia, Indonesia, International (USD); a Malaysia payroll page | observed |
| Customers shown | SGX Building Solutions; ENSO Bali | observed |
| Delivery | Web and mobile; guided onboarding with industry playbooks; in-app AI assistant "Polaris" plus human support | observed |
| Industries | F&B, Retail, Distribution, Hospitality and PMS, Construction, Services, Healthcare and Pharmacy | observed |

## 4. Reverse-engineered functional model

### 4.1 Five connected workflows [observed: home, why-DizLog]

1. **Sell to cash:** order or POS sale → payment → inventory update → accounting and reporting.
2. **Procure to pay:** site/outlet request → approval → RFQ and bid comparison → purchase order → receive and match → pay.
3. **Record to report:** documents → general ledger **via posting rules** → bank reconciliation → reports.
4. **Workforce to payroll:** employee record → attendance (including biometric) → leave and requests → pay run → payslips, bank files, statutory files.
5. **Reservation to checkout:** booking → front desk → folio charges from outlets → accounting → revenue analytics.

The principle, in their words paraphrased: capture each event once and keep stock, cash and reporting current. [observed]

### 4.2 Modules and notable capabilities

| Module | Notable capabilities [observed] |
|---|---|
| **POS** | Works offline and syncs on reconnect; senior-citizen and PWD discounts still apply offline; BIR Z-reading exports by month or year; mall sales files for Ayala, RLC and CPF malls (including offline-sold days); table reservations with deposits; multiple floor layouts; split bills; kitchen slips and display; server assignment; weighing-scale integration; kiosk self-order; lot and expiry selection at checkout; USD-sale / PHP-change for duty-free; PIN-protected cash drawer; role permissions on discount/refund/reports; charge-to-room into the hotel PMS |
| **Inventory** | Multi-location stock; item master, variants, units and conversions; bundles, ingredients, recipes with yield and loss; lot, batch, serial and expiry; purchase requests and orders; partial receiving and discrepancies; transfers with approval; counts and stocktakes; **perpetual moving-average costing**; net supplier cost after ordered deductions; suggested sale-price review when cost changes; replenishment forecasting that can auto-draft purchase orders; valuation and aging |
| **WMS** (new) | Receive against ASN or PO; inspect; directed put-away to bins; wave picking with barcode validation; pack; dispatch with manifests and COD; cycle counts with variance approval; returns; quarantine; full task audit trail |
| **Accounting** | Bank statement import with suggested matches and bank rules; chart of accounts and GL **fed by posting rules**; payables with batch payment runs and credit memos; receivables; combined reporting across owned businesses (explicitly **not** statutory consolidation); P&L layouts with industry presets; BIR-related expense handling; document capture (extracted invoice fields beside the source); departments, outlets and cost centers for responsibility reporting; Polaris answers about the ledger. Works standalone |
| **HR & Payroll** | Payroll for "any country" configured with local rules; smart holiday calendars per location; employee requests (schedule change, overtime, undertime, official business, attendance correction); per-employee approval hierarchy and manager inbox; reopen an approved payroll; payslips with loan balances; **Philippines statutory set: SSS, PhilHealth, Pag-IBIG, BIR withholding (1601-C, 2316, annual 1604-C with alphalist), 13th-month pay, SSS/Pag-IBIG loans, bank files**; ZKTeco biometric devices; guided self-onboarding; Excel bulk update; "AI Alerts before payday" add-on |
| **Hospitality** | Native PMS (rooms, rates, reservation calendar, folios, housekeeping, night audit); **housekeeping deducts amenities from inventory**; Channex channel manager; direct booking engine; revenue management with rate recommendations; group bookings; TTLock smart-lock door codes; or keep **Cloudbeds** as PMS and connect outlets, folios, inventory and ledger to it |
| **Construction** | Project planning with baselines and revision history; Excel BOQ import with warnings preview, versioned approval and variation orders; jobs and job cards with accomplishment reporting by floor/zone; reserve-issue-return of project materials; site request → approval → RFQ → PO with **supplier portal**; budget, committed and actual by cost component; earned value, forecast at completion, projected margin; month-end contract revenue posted to the ledger; labour cost allocated from payroll to projects; six ready-made roles (Project Manager, Site Staff, Purchasing, Procurement, Logistics, Construction Accounting) |
| **AI** | **Polaris** (in-app help and business questions), **AI Alerts** (exception feed such as overdue invoices, possible duplicate bills, stock near expiry; avg-resolution metric), **Targets** (nightly readings against goals, e.g. food cost; shown as a staging preview with sample data) |

### 4.3 Public API and webhooks [observed: /api]

- Read: locations, products, inventory (on-hand, reserved, available per location), customers, orders (POS, online, marketplace), sales orders, invoices. Write: create customers and **draft** sales orders only.
- **Safety design:** scoped keys read-only by default, write granted per resource; keys expire within at most one year; sales orders from the API arrive as **drafts that take no payment and move no stock until staff confirm**; HMAC-SHA256-signed webhooks with about 15 minutes of retries; idempotency keys; per-application usage and key-change logs; one application per external system with its own rate limit.
- Webhook events: product created/updated, inventory updated, customer created/updated, sales order created/updated, invoice created/paid.
- Access paths: merchants create keys inside the app; developers get a free 30-day sandbox business; technology partners get certified and listed. The sample request targets host `api-payroll.dizlog.com` with an `x-api-key` header and cursor pagination. [observed]

### 4.4 Integrations [observed: 20 listed]

Meta Lead Ads, WhatsApp Business, Cloudbeds, Channex, TTLock, Ayala/RLC/CPF mall reporting, GrabFood, Foodpanda, Deliverect, Shopify, TikTok Shop, Shopee, Xero, Stripe, PayPal, iPay88 QRIS, GCash, Maya, ZKTeco, and its own API.

## 5. Pricing and packaging [observed, Philippines list, 2026-12-14]

| Item | Price |
|---|---|
| ERP Core | ₱2,199 / month; choose up to 2 of POS, Inventory, PMS |
| ERP Advanced | ₱4,299 / month; choose up to 3 of POS, Inventory, Accounting, HR & Payroll, CRM, Online Store, PMS, Reporting/AI Insights |
| ERP Enterprise | ₱7,999 / month; all eligible modules including WMS; base allowance 2 locations, 3 registers, 2 warehouses, 3 accounting users |
| Standalone examples | POS from ₱2,750 per store per month billed annually; HR & Payroll from ₱1,700 per employee per year; Accounting from $24 per company per month |
| Metered units | extra locations, registers, warehouses, accounting users at published unit prices; HR billed per active employee |
| One-time | "Standard Launch Support" ₱9,999 in the sample configuration; hardware and devices priced separately (VAT-exclusive) |
| Offers | new customers: 15% off monthly software for 12 months, or annual with 2 months free; payroll switching offer: pay 50% of current payroll invoice for companies with 50+ employees, price floor ₱50 per employee per month, free migration, sign by 31 January 2027 |
| Conversion path | 7-day sample-data demo, no card; "Request a reviewed quote", no payment; live demo booking |

**Packaging pattern [inferred]:** a small number of tiers gate **how many modules** you may pick, while quantities of locations, registers, warehouses and accounting users are metered units, and implementation is a separately priced service. Prices are published and a configurator produces an estimate, which [inferred] is uncommon among ERP vendors; the vendor says its comparison pages contrast it with Odoo, NetSuite, Business Central, SAP Business One and Acumatica on pricing, payroll in your country and time to go live [observed: why-DizLog].

## 6. Inferred architecture

[inferred] — nothing below is stated by the vendor except where marked.

```text
Clients: web app (web.dizlog.com) · mobile POS / field / HR apps · kiosk · devices (scales, printers, ZKTeco, locks)
   │
   ▼
Multi-tenant business core (customers, suppliers, items, locations, employees, roles)
   ├─ Transaction modules: POS · Orders · Purchasing · Inventory/WMS · Projects · PMS · Payroll
   │        every module emits business events ──►  POSTING-RULES ENGINE  ──► General ledger / AR / AP
   ├─ Entitlement layer: tier + module picks + metered units (locations, registers, warehouses, users)
   ├─ Approvals and roles: per-employee hierarchies, role templates, branch scoping
   └─ Integration layer: signed webhooks · scoped API keys · idempotency · connector catalog
AI layer: Polaris (assistant) · AI Alerts (nightly exceptions) · Targets (nightly readings vs goals)
```

- **Posting rules are the spine.** The site says posting rules send each sale, bill and stock movement to the right accounts. A rules table rather than hard-coded accounting is the pattern to understand. [observed statement; internals inferred]
- **Offline-first POS** with deferred sync and compliance rules enforced offline is observed behaviour; the sync and conflict design is **[unknown]**.
- The public marketing site is a React single-page app (build assets named `static/css/main.*.chunk.css`) [observed]; the API host name `api-payroll` suggests the platform's API surface may have grown from payroll [weak inference]; back-end language, cloud and database are **[unknown]**.
- AI features are labelled by availability ("where supported by your plan and modules") and the Targets card is explicitly a **staging preview with sample data**, so treat Targets as not yet generally available. [observed]

## 7. Strengths, weaknesses, risks

**Strengths worth learning from:** one entry per event with posting rules; module entitlement with metered units; Philippine compliance depth (BIR, mall files, statutory payroll, discounts offline); API designed to be safe by default (drafts, scoped keys, signatures); hospitality and construction as **vertical packages over the same core**; published prices plus a configurator; guided onboarding playbooks per industry; honesty labels such as "illustrative view with sample data" and "does not replace statutory consolidation".

**Weaknesses or limits [observed or inferred]:** breadth means depth per module is **[unknown]** until a demo; AI alerting and targets are partly preview; implementation fee and "2 weeks to live" are vendor claims; per-module depth for construction (for example percentage-of-completion accounting detail) was in collapsed FAQs and is **[unknown]**.

**Risks FDG must not inherit:** an ERP-sized scope is a multi-year program; FDG's own gates ("Architecture Complete, Build Narrow" and "Exist First, Enhance by Traceable Patches", cited in [[20_FPJIS_FDG_Project_Intelligence_System/34_Hospitality_Operations_and_Hotel_Management_Blueprints/00_Master_Index|FPJIS-HOSP-0000]]) apply; payroll and BIR rules are regulated and need legal and professional validation ([[13_FDG_Legal_Intelligence_System/09_Procurement_and_Commercial_Law/FLIS-0900 - Procurement and Commercial Law|FLIS-0900]]); anything touching accounts, roles or subscriptions needs [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0805 - JWT Session Revocation and Account Deletion Gate|FSIS-0805]] and [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804]] tests.

## 8. FDG reuse map

| DizLog pattern | FDG existing asset | Action | Notes |
|---|---|---|---|
| Shared masters; one event feeds stock and ledger | [[11_FDG_Business_Intelligence_System/06_Business_Architecture/FBIS-ARCH-CBC-001 - FDG Common Business Core Architecture|FBIS-ARCH-CBC-001]], [[11_FDG_Business_Intelligence_System/05_Business_Knowledge_Architecture/FBIS-DATA-CBDM-001 - Philippine Common Business Data Model|FBIS-DATA-CBDM-001]] | **REUSE** | Already FDG's stance; this dossier adds evidence for the **posting-rules** mechanism, which should be specified as a data-driven rules table in the Common Business Core. |
| Build order for the core | [[11_FDG_Business_Intelligence_System/16_Strategic_Roadmap/FBIS-ROADMAP-CBC-001 - Common Business Core Development Sequence|FBIS-ROADMAP-CBC-001]] | **EXTEND** | Use DizLog's module list to sanity-check the sequence; do not reorder without an owner decision. |
| Hotel PMS plus outlets plus folio charges; housekeeping drawing down stock | [[20_FPJIS_FDG_Project_Intelligence_System/34_Hospitality_Operations_and_Hotel_Management_Blueprints/02_Capability_and_Module_Architecture|FPJIS-HOSP capability architecture]], [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-ODOO-OGIS-001 - Odoo OGIS Hospitality Reference|Odoo OGIS]], [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-EXCEED-HMS-001 - Exceed Hotel Software Reference|Exceed HMS]] | **EXTEND** | Add the "native PMS **or** connect existing PMS (Cloudbeds)" duality and Channex-style channel interface as replaceable adapters. |
| POS with BIR and mall compliance, offline | [[Projects/Active/AI/README|AI projects (FDG-ERP restaurant prototype)]] | **EXTEND** | Treat BIR Z-reading, SC/PWD discount offline rules and mall sales files as a Philippine compliance pack, separate from the POS core. |
| Payroll with SSS/PhilHealth/Pag-IBIG/BIR outputs | [[11_FDG_Business_Intelligence_System/08_Business_Operating_System/FBIS-OPS-PAYROLL-001 - FDG Payroll Portable Edition|FBIS-OPS-PAYROLL-001]] | **EXTEND** | Use the output list above as a completeness checklist; rates and forms must be sourced from current agency publications, not from this dossier. |
| Project costing: BOQ import, variations, committed vs actual, EVM, supplier RFQ and portal | [[Projects/Active/FDG QTO BOQ Estimate Toolkit/README|QTO BOQ toolkit]], [[Projects/Active/FDG Construction Procurement and Materials Control/README|Procurement]], [[Projects/Active/FDG Construction Scheduling and Cost Controls/README|Scheduling & Cost]], [[Projects/fdg-construction-os/README|fdg-construction-os]] | **EXTEND** | Strongest overlap with existing FDG work; DizLog shows the **joined** record (BOQ + jobs + purchasing + labour + ledger) FDG's separate toolkits lack. |
| Module entitlements and metered units | [[Projects/Active/FDG Business Platform/README|FDG Business Platform]] modular subscription | **EXTEND** | Same model: tier gates module count; meter locations, registers, warehouses, users. |
| API: scoped keys, drafts-not-surprises, signed webhooks, idempotency | [[Projects/Active/FDG Business Platform/README|Business Platform]] server patterns; [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]] | **REUSE** as acceptance checklist | Directly maps to webhook-signature, idempotency and least-privilege tests. |
| AI exceptions feed and targets | [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-GAUZY-001 - Ever Gauzy Business Operations Reference|Gauzy reference]], FBIS analytics | **ADAPT** | Treat as post-core capability; requires trustworthy data first. |
| Published prices plus configurator | FPJIS commercialization thesis [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-COM-0001 - FDG Business Platform Commercialization Thesis|FPJIS-COM-0001]] | **ADAPT** | Evidence for transparent pricing as a differentiator in Philippine ERP sales. |

**Do not copy:** DizLog branding, page copy, screenshots, UI layouts, module names where distinctive (for example "Polaris"), or its price list. The extraction is of **business logic and architecture**, consistent with the rule recorded in -001.

## 9. Open questions (all **[unknown]** until a demo or trial)

1. Posting-rule configuration model and how a rule change affects past periods.
2. Offline POS sync and conflict handling.
3. Real depth of the construction module (percentage-of-completion, retention, variation approval chain).
4. Whether Targets and AI Alerts are generally available in the Philippines.
5. Who validates payroll statutory computations and how often rates are updated.

A demo account needs a signup; **not done, needs the founder's explicit approval.** A live demo with a specialist is the no-account alternative.

## 10. Sources (captured 2026-12-14; paraphrased, none reproduced)

https://www.dizlog.com/ · `/pricing` · `/ai` · `/pos` · `/inventory` · `/wms` · `/hr-payroll` · `/accounting` · `/hospitality` · `/construction` · `/api` · `/integrations` · `/why-dizlog` · `/sitemap.xml`. Superseded source links from -001: `helpcenter.dizlog.com/en/` (HTTP 404 on capture), `web.dizlog.com/demo` (signup-gated).

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[11_FDG_Business_Intelligence_System/13_Case_Studies/13_Case_Studies_Master_Index|13 Case Studies Master Index]] → [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-DIZLOG-001 - DizLog Business Platform Reference|FBIS-CASE-DIZLOG-001]] → this document

## 11. Connected FDG knowledge

- [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-RE-0001 - Post-FBPOIS Reuse Map from BuildWell and DizLog|Post-FBPOIS reuse map]]
- [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-BUILDWELL-001 - BuildWell Contractor Estimating and Invoicing Reverse-Engineering Dossier|BuildWell dossier]]
- [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS_PayMongo_Phase_1_Case|PayMongo Phase 1 case]] (Philippine payment rails: GCash, Maya, QR Ph)
- [[11_FDG_Business_Intelligence_System/11_FDG_Business_Intelligence_System_Master_Index|FBIS Master Index]]
