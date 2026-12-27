---
document_id: FBIS-CASE-DIZLOG-002
title: DizLog Cloud ERP Public-Information Analysis
status: Research evidence; not an FDG standard; not build authorization
classification: External product benchmark (public-information functional analysis)
owner: FBIS Business Intelligence (case studies); consumers FPJIS hospitality blueprints, FDG Business Platform, FBIS Common Business Core
created: 2026-12-14
capture_date: 2026-12-14
extends: FBIS-CASE-DIZLOG-001
source_scope: Public pages of www.dizlog.com (rendered in a browser), its public sitemap and public API documentation page
change_policy: Additive only; FBIS-CASE-DIZLOG-001 is preserved unchanged except for a dated pointer
---

# FBIS-CASE-DIZLOG-002 — DizLog Cloud ERP Public-Information Analysis

> **Plain-language summary.** DizLog is a cloud ERP sold in the Philippines (and four other countries) as separately priced modules — point of sale, inventory, accounting, HR and payroll, hotel property management, warehouse management, construction project costing — that all post into one shared ledger and stock record. Its distinctive design is that **one transaction (a sale, a bill, a stock move, a payroll run) is entered once and flows through "posting rules" into stock, accounting and reports.** [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-DIZLOG-001 - DizLog Business Platform Reference|FBIS-CASE-DIZLOG-001]] captured that lesson at a high level in 2026-10; this dossier adds the current detail needed to plan real projects.

## 1. Purpose and status

Preserve a detailed, evidence-labelled picture of DizLog's product, packaging, integrations, API and construction and hospitality verticals, so FDG can reuse **patterns** in projects that follow FBPOIS. It is not an FDG standard and authorizes nothing. The earlier case study's rule stands: **do not build a screen-by-screen clone.**

Evidence labels: **[observed]** visible on a public page; **[inferred]** reasoned from observed facts; **[unknown]** not visible without an account or demo. Vendor statements are claims, not verified performance. Format follows [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0008 - SurgePV Benchmark and Evidence Register|FEIS-SOLAR-0008]].

## 2. Capture method and limits

- **Public information only.** No account, no demo sign-up (the free demo needs a signup, so it was **not** entered), no login, no traffic interception, no decompilation. `robots.txt` was not blocking. About 14 pages rendered in a browser on 2026-12-14 (the site is a client-rendered React application, so plain HTML is an empty shell).
- **Terms and Conditions (last updated 2026-10-05, read 2026-12-27):** a keyword search found no clause on automated reading of the public pages, reverse engineering or competing products.
- **Read:** home, pricing, AI, POS, inventory, WMS, HR and payroll, accounting, hospitality, construction, API, integrations, why-DizLog; the 72-URL sitemap for structure.
- **Not captured:** the product itself; collapsed FAQ answers (most pages); the five ERP comparison pages (Odoo, NetSuite, Business Central, SAP Business One, Acumatica); F&B, distribution, retail and healthcare vertical pages; customer stories; the 9-page help-center section; the API reference docs.
- **Link changed:** the earlier case study cites `https://helpcenter.dizlog.com/en/`, which returned **HTTP 404 on 2026-12-14**; `https://web.dizlog.com/demo` is the signup-gated demo.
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

## 4. Functional model, as described on public pages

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

**Packaging pattern [inferred]:** a small number of tiers gate **how many modules** you may pick, while quantities of locations, registers, warehouses and accounting users are metered units, and implementation is a separately priced service. Prices are published and a configurator produces an estimate; the vendor says its comparison pages contrast it with Odoo, NetSuite, Business Central, SAP Business One and Acumatica on pricing, payroll in your country and time to go live [observed: why-DizLog].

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
- The public marketing site is a React single-page app [observed]; back-end language, cloud and database are **[unknown]**.
- AI features are labelled by availability ("where supported by your plan and modules") and the Targets card is explicitly a **staging preview with sample data**, so treat Targets as not yet generally available. [observed]

## 7. Strengths, limits and FDG's own rules

**Strengths worth learning from:** one entry per event with posting rules; module entitlement with metered units; Philippine compliance depth (BIR, mall files, statutory payroll, discounts offline); API designed to be safe by default (drafts, scoped keys, signatures); hospitality and construction as **vertical packages over the same core**; published prices plus a configurator; guided onboarding playbooks per industry; honesty labels such as "illustrative view with sample data" and "does not replace statutory consolidation".

**What FDG did not check:** the depth of each module, including construction (for example percentage-of-completion accounting, which was in collapsed FAQs); "typically live in 2 weeks" is the vendor's statement; the site labels part of its AI targets view as a preview with sample data.

**Rules for FDG's own work (not findings about DizLog):** an ERP-sized scope is a multi-year program; FDG's own gates ("Architecture Complete, Build Narrow" and "Exist First, Enhance by Traceable Patches", cited in [[20_FPJIS_FDG_Project_Intelligence_System/34_Hospitality_Operations_and_Hotel_Management_Blueprints/00_Master_Index|FPJIS-HOSP-0000]]) apply; payroll and BIR rules are regulated and need legal and professional validation ([[13_FDG_Legal_Intelligence_System/09_Procurement_and_Commercial_Law/FLIS-0900 - Procurement and Commercial Law|FLIS-0900]]); anything touching accounts, roles or subscriptions needs [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0805 - JWT Session Revocation and Account Deletion Gate|FSIS-0805]] and [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804]] tests.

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
- [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-BUILDWELL-001 - BuildWell Contractor Estimating and Invoicing Public-Information Analysis|BuildWell dossier]]
- [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS_PayMongo_Phase_1_Case|PayMongo Phase 1 case]] (Philippine payment rails: GCash, Maya, QR Ph)
- [[11_FDG_Business_Intelligence_System/11_FDG_Business_Intelligence_System_Master_Index|FBIS Master Index]]

## 12. Second-pass capture — 2026-12-14 (additive; sections 1–11 above are preserved)

About 20 further pages were read, and the FAQ answers hidden behind accordions were read from the page text. Labels as before.

### 12.1 Open questions from section 9 that are now answered

| Earlier question | Finding |
|---|---|
| Construction revenue accounting | **Percentage-of-completion is supported using the cost-to-cost method**; the monthly run shows under- and over-billing and provides for expected losses; the draft is reviewed before posting to the ledger [observed: /construction FAQ] |
| Variation orders | Added as a **new version on top of the approved base BOQ**; once approved, contract value and budget flow into project figures [observed] |
| Who validates payroll statutory rules | Not stated; ready-made rules are named (below). Validation responsibility remains **[unknown]** |
| Offline POS | Selling continues offline with SC/PWD discounts and discount codes, and syncs on reconnect [observed]; **conflict handling remains [unknown]** |

### 12.2 New observed capabilities

| Area | Findings |
|---|---|
| **Accounting controls** | "Financial audit controls": review accounting discrepancies and captured changes, export the history, and **require a different person to approve manual journals** (maker–checker); history begins when capture is enabled and does not repair or certify existing accounts. Opening balances are imported; posting rules **and per-product inventory accounts** decide where sales, purchases and stock movements land. Combined reports are management reporting, not statutory consolidation. Balance sheet and cash-flow statements exist beside configurable P&L layouts. |
| **Philippine POS compliance** | A **BIR POS compliance journal** lists receipts, reprints, voids, refunds and X and Z readings per register and period. |
| **Payroll** | Ready-made rules named for the Philippines (SSS, PhilHealth, Pag-IBIG, BIR) **and Malaysia (EPF, SOCSO, EIS, PCB)**. An approved payroll can be **reopened, adjusted and re-approved with an audit trail**. Payslip release can be automatic on approval or manual by authorized staff, with location overrides. Multiple shifts per day; paid breaks tracked; ZKTeco devices with cloud push connect directly, other devices via bulk timesheet import. Per-employee approval hierarchies. |
| **F&B** | KDS tickets with status; table and floor layouts mapped to registers; open tickets and named tickets, merge and **partial-quantity split bills**; recipe costing with yield and batch loss; ingredient stock deducted when a linked menu item sells; kitchen market lists turned into approved purchase requests and grouped PO drafts. |
| **Distribution** | Central purchasing from many outlets grouped by supplier with approval trail; RFQ and bid comparison; **field reps capture orders offline and sync them as drafts**; **credit holds** stop orders for over-limit or overdue customers; customer price lists apply automatically; **price-check on imported spreadsheets** with a tolerance review; LPG cylinder tracking per customer; dispatch board with rider routes, manifest, shipment weights and COD. |
| **Retail** | A "Retail Outcomes" dashboard (net sales, margin, basket size, in-stock rate by store) plus a self-refreshing live POS dashboard with staff leaderboard; marketplace sync; partial credit-note tender. |
| **Healthcare and pharmacy** | Lot and expiry enforced at checkout; senior and PWD discounts; appointments with reminders; assigned physician and member codes on customer profiles. The vendor states **clinical records stay in the customer's clinical system** — an explicit scope boundary. |
| **Services** | Quote-to-cash with one-click quote to invoice; recurring invoices with reminders; numbered **QR item labels** at counter drop-off for repair and laundry; job profitability; sales targets and commission charts. |
| **Project costing** | Estimates, invoices, purchases, bills, expenses and labour hours tagged to a project; income, cost and profit side by side; labour costed at each employee's pay rate; bills created straight from supplier receipts. |
| **Payments** | Stripe, PayPal, GCash, Maya and iPay88 QRIS; QR payment at store checkout and cash on delivery; batch supplier payment runs with credit memos; AP and cheque vouchers; a report of custom-method payments missing a reference. |
| **Online store** | No-code branded store sharing stock with POS; QR payment at checkout; pre-order links; orders land in the same back office. |

### 12.3 Positioning and references

- **Comparison pages:** DizLog publishes comparison pages, including one on Odoo. For itself it describes pricing by location, register and warehouse, no paid seat for cashiers, and fixed-price implementation packages. FDG did not check its statements about other vendors and does not repeat them; use each vendor's own pages.
- **Customer references shown:** SGX Building Solutions; ENSO Bali; resort and hotel names including Taps View Resort, Jamboo Kingdom Hotel & Resort, Oryza Hotel, Anam Beach Resort and Loreland Farm Resort; an education segment. No outcome metrics were published on the page read. [observed]

### 12.4 Additional FDG implications

| Pattern | FDG anchor | Action |
|---|---|---|
| **Maker–checker on manual journals; reopen-with-audit for payroll** | [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]]; [[11_FDG_Business_Intelligence_System/08_Business_Operating_System/FBIS-OPS-PAYROLL-001 - FDG Payroll Portable Edition|FBIS-OPS-PAYROLL-001]] | **REUSE** as design rules for the Common Business Core |
| **Explicit scope boundary ("clinical records stay elsewhere")** | [[11_FDG_Business_Intelligence_System/06_Business_Architecture/FBIS-ARCH-CBC-001 - FDG Common Business Core Architecture|FBIS-ARCH-CBC-001]] | **REUSE**: every FDG module should state what it deliberately does not hold |
| **Drafts from offline reps; credit holds; spreadsheet price checks** | [[Projects/Active/FDG Business Platform/README|FDG Business Platform]] | **EXTEND** as validation-contract examples |
| **Cost-to-cost revenue and project profitability from one record** | [[Projects/Active/FDG Construction Management Professional Toolkit/README|Management Pro]], [[Projects/Active/FDG Construction Scheduling and Cost Controls/README|Scheduling and Cost]] | **EXTEND**; the method is standard accounting and should be specified by a qualified owner, not copied |
| **QR item labels for tracked customer items** | [[14_FDG_Service_Intelligence_System/README|FDG Service Intelligence]] | **ADAPT** for service intake flows |

### 12.5 Still unknown after the second pass

Posting-rule configuration and period-change behavior; offline conflict handling; payroll rate maintenance and validation owner; whether Targets and AI Alerts are generally available in the Philippines; real implementation effort behind "2 weeks to live". These need a live demo (no account) or a trial (account; needs the founder's approval).

> **Wording reviewed 2026-12-27.** Statements about named companies and people were checked against the FDG legal line and reworded where needed. The change list is in [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]].
