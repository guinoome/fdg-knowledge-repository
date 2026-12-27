---
id: FEIS-SOLAR-0008
title: SurgePV Benchmark and Evidence Register
status: Research Source Analysis / Additive Upgrade Input
classification: External Product Benchmark
owner: FEIS Solar Energy Intelligence
created: 2026-12-05
source_scope: Public pages of https://www.surgepv.com/ (marketing pages, free tools, Philippines compliance section)
capture_date: 2026-12-05
change_policy: Additive only; preserve all existing FDG Solar knowledge
---

# FEIS-SOLAR-0008 — SurgePV Benchmark and Evidence Register

## 1. Purpose and status

This register records what the public SurgePV website states about its product, packaging, calculation methods and content strategy, so that the FDG Solar Visayas calculator upgrade can be compared against a current commercial reference. It extends the benchmark series [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0001 - Solset Benchmark Extraction and FDG Gap Analysis|FEIS-SOLAR-0001 (Solset)]], [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0004 - Arka360 Philippines Benchmark and Incremental Enhancement Register|FEIS-SOLAR-0004 (Arka360)]] and [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0005 - Photonik Benchmark and Incremental Enhancement Register|FEIS-SOLAR-0005 (Photonik)]]. It does not replace or reduce any of them. The derived recommendations are in [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0009 - SurgePV Gap Analysis and FDG Solar Update Roadmap|FEIS-SOLAR-0009]].

Evidence labels used throughout:

- **[observed]** stated on a public page, with the page path (host is https://www.surgepv.com).
- **[inferred]** a reasoned conclusion from observed text; not stated by SurgePV.
- **[unknown]** not visible without login, a demo, or further capture.

SurgePV marketing statements are claims by a vendor, not verified performance. Nothing here has been tested against the SurgePV product itself. Text is paraphrased; no pages are reproduced.

## 2. Capture method and limits

- Access path that worked: plain HTTPS fetch of public pages from the local machine (HTTP 200, no challenge page). The Chrome-extension path from the earlier side-panel session was not needed. `robots.txt` allows all user agents and only sets a 10-second crawl delay for two SEO bots; fetches were spaced one second apart and limited to about 22 pages. [observed: /robots.txt]
- Terms & Conditions (effective 2025-08-18, read 2026-12-27): they cover the platform, applications and related services, and bar reverse engineering, copying or reselling them. A keyword search found no clause on automated reading of the public pages. FDG used no account and did not use the product. Future captures are read by hand, or with SurgePV's permission (R1, R8).
- Site size: the sitemap index lists 15 sub-sitemaps. Counts read from five of them: core 441 URLs, software 330, hubs 99, reviews 39, glossary 408, plus blog and eight language sitemaps (ar, de, es, fr, it, pl, pt, tr) not counted. [observed: /sitemap.xml and sub-sitemaps]
- Pages fetched (22) and read, mostly the first 40 to 130 lines of text: home, pricing, product pages (3D roof, shading, generation and financial tool, proposals, storage design, CRM, Clara AI), security, the Philippines compliance hub, the Philippines ROI calculator, the ERC net-metering guide, and four free tools (system size, solar calculator, ROI payback, string sizing). Fetched but not reviewed: /solar-designing, /for-solar-installers, /markets, /tools index, the Philippines comparison page. Only the opening part of several product pages was read, so absence of a feature from this register is weak evidence that it is absent from the site.
- Not captured: the product itself (login or demo only), the blog, glossary, reviews, comparison pages, case studies, the 36-tool free list beyond what the sitemap names, and the non-English sites. These are [unknown] for this register.
- No account was created, no form submitted, no file downloaded.

## 3. Positioning and business model

- **Positioning.** Cloud solar design and proposal software for installers and EPCs; one workflow from roof model to shading, yield, electrical design, storage, financials and a customer proposal. The home page headline promises "numbers you can stand behind". [observed: /]
- **Wording of recent pages.** Product pages state their limits: outputs "depend on inputs and review", users are told to confirm features "in your edition" during a demo, and the pages repeatedly say AI output does not replace site verification or engineering review. SurgePV also states it does not publish customer names or performance outcomes without consent and substantiation. [observed: /, /shadow-analysis, /clara-ai].
- **Go-to-market.** Demo-led. Every call to action is "Book Free Demo"; the pricing page states that the demo is not a subscription, needs no credit card and is not a self-service trial. [observed: /pricing, /clara-ai]
- **Company.** SurgePV Technologies Ltd with a London registered address in the footer; authors on the site include co-founders and an editorial contributor. [observed: footer, author blocks]
- **CRM.** SurgePV states it ships no CRM of its own; it points to a separate partner product (QuickEstimate by another company) with no data sync between the two. [observed: /crm]
- **Services.** A "Solar Design Services" line (3D pre-design, post-design, rooftop and ground-mount detailed engineering, permit plan sets for US and Canada, civil and structural, site survey, MW-scale project management, electrical CEIG drawings) delivered "through a trusted partner". [observed: nav on all pages]
- **Security and trust.** Trust-center page claims AES-256 at rest, TLS 1.3, role-based access, SAML/OIDC SSO, 99.9% uptime SLA for enterprise, 72-hour breach notice. Certification status is stated as "aligned" with ISO 27001 (audit scheduled Q3 2026) and SOC 2 Type II "in progress" (expected Q4 2026). [observed: /security]. These are SurgePV's own statements; FDG did not check current certification status.

## 4. Feature inventory (module level)

| Module | What the public page says | Label |
|---|---|---|
| Solar designing / 3D roof | AI-assisted 3D roof model from available imagery including dormers and pitched roofs; designer must verify dimensions; no uniform LiDAR coverage or fixed accuracy promised | [observed: /3d-solar-roof-design, /] |
| Panel layout | Module placement with usable-area and service-access checks; array layout tied to shading assumptions | [observed] |
| Shading | 8,760-hour (hourly full-year) shade simulation, sun-path diagram, obstruction modelling (trees, buildings, chimneys), colour-coded irradiance maps per roof face, tilt/azimuth guidance | [observed: /shadow-analysis] |
| Yield | Monthly and annual production, performance ratio, loss map (soiling, mismatch, wiring, temperature, inverter clipping); P50/P90 presented as a "workflow" with the caveat that a typical meteorological year does not establish P50 and the user should ask what uncertainty method the edition provides | [observed: /shadow-analysis, /generation-financial-tool] |
| Financial | Cost, LCOE, NPV, IRR, payback, tariff-based savings, cash/loan/lease/PPA comparison. Page includes a worked illustration with stated assumptions (flat benefit, no tax, no degradation) explicitly labelled not a product output | [observed: /generation-financial-tool] |
| Electrical engineering | Stringing, conductor sizing, single-line documentation, bill of materials; PDF/DXF exports "to be confirmed in the demo"; drawings need the responsible engineer's review | [observed: /] |
| Storage | System type chosen at project creation (on-grid, hybrid, off-grid); four storage modes gated by system type and tariff type (time-of-use unlocks all four, flat tariff leaves only backup modes); six metering arrangements; critical-load backup sizing; example shows 13.5 kWh, 12 h backup, 20% reserve | [observed: /solar-storage-design] |
| Proposals | Branded PDF and web proposal, templates, multilingual templates, financing comparison, 2D/3D visuals, BOM; off-grid proposal specification cited as 18 pages | [observed: /solar-proposals, /solar-storage-design] |
| Clara AI | Assistant inside the project; the page says it does not guarantee code compliance or approval and lists what to inspect; actual commands and scope not published | [observed: /clara-ai]; capabilities [unknown] |
| Compliance library | Guides and tools by country (NEC 690 for USA, plus Philippines, India, Australia, UK and others) | [observed: /solar-compliance sitemap and hub] |
| Integrations, API, mobile app, offline mode | Not stated on the pages read | [unknown] |
| Equipment database, irradiance data source, imagery provider | Not named on the pages read; one page says only to "check the data source" | [unknown] |

## 5. Pricing and packaging

Captured 2026-12-05 from /pricing. Prices change; re-capture before using any figure.

| Plan | Annual (per user) | Annual total | Monthly (per user) | India annual / monthly per user |
|---|---|---|---|---|
| Individual (1 seat) | $1,899 | $1,899 | $259 | ₹70,000 / ₹12,500 |
| 3 seats required | $1,599 | $4,797 | $199 | ₹60,000 / ₹7,500 |
| 5 seats required | $1,399 | $6,995 | $179 | ₹50,000 / ₹6,000 |
| Enterprise | custom | custom | custom | custom |

- Rupee prices carry 18% GST; the USD cards also show "+ 18% GST". [observed] Whether GST applies to buyers outside India is [unknown].
- Every seat plan names the same inclusions: unlimited projects, AI designing, shadow analysis, generation and financial analysis, proposals, 3D embedded design, DC stringing, onboarding and support. Enterprise adds unlimited users, volume discounts, an account manager and priority support. [observed]
- A "Black Friday" banner (20% off annual, 10% off monthly, "valid through December 1") was visible on 2026-12-05. Whether the listed prices include that discount is [unknown].
- The page text also describes a source-data note saying the amounts match a live check on 30 November 2026. [observed]
- [inferred] Packaging: the price per seat falls as the number of seats rises, with no feature tiers.

## 6. Workflow and UX

Published sequence: site model, array and shade, energy and money, handoff (electrical support, BOM, proposal). [observed: /]. For storage the sequence is site, design, generation, storage, financials, proposal in one project. [observed: /solar-storage-design]

Other UX facts:

- Free tools are the only no-signup interaction on the site. The system-size tool accepts either a monthly bill or annual kWh, a state picker with a built-in sun-hours and tariff preset per US state, a panel-wattage selector, a generation-factor field (default 78%) and an offset goal (50, 100, 120%). Outputs are system kW, panel count, annual production, estimated roof area and illustrative energy value. [observed: /tools/system-size-calculator, /tools/solar-calculator]
- The older "solar-calculator" variant additionally applies orientation factors (south 1.0, southwest/southeast 0.95, east/west 0.85, north 0.70) and an area allowance of 17.5 sq ft per panel. [observed: /tools/solar-calculator]
- The ROI tool exposes system size and cost, federal and state incentives, rate escalation, net-metering mode (100%, 75%, none), degradation, maintenance cost, and returns simple payback, NPV, IRR and a year-by-year table. [observed: /tools/roi-payback-calculator]
- The string-sizing tool has a design mode and a check mode, panel and inverter preset lists, temperature adders by mounting type (roof under 6 in standoff +35 C, rack +30 C, ground +25 C) and separates the two temperature coefficients (Voc and Vmp), citing NEC 690. [observed: /tools/string-sizing-calculator]
- The system-size tool carries the caution that an annual-energy offset target is not hourly load coverage. [observed]
- Access: the product itself is reached through a booked demo. [observed]

## 7. Calculation and data methods (as stated)

Only methods SurgePV itself writes down are recorded. The full engine behaviour is [unknown].

1. **Philippines simple ROI formula.** Annual yield = system kWp x peak sun hours x 365 x performance ratio (0.78 to 0.82 suggested). Annual savings = yield x self-consumption share x retail rate + yield x export share x export rate. Payback = system cost / annual savings. [observed: /solar-compliance/philippines/tools/solar-roi-calculator]. I re-computed the page's first worked example (5 kWp, 4.8 PSH, PR 0.80, 70% self-consumption, PHP 11.00 retail, PHP 5.50 export, PHP 275,000): yield 7,008 kWh, savings PHP 65,525, payback 4.2 years. The arithmetic is correct. The page's own caveats say the formula omits degradation, rate escalation, inverter replacement, cleaning and batteries.
2. **Export-rate rule.** The page insists that exports earn a generation-only blended rate, not the retail rate, and warns that using retail for both overstates savings. [observed]. This is the single most useful modelling point on the page; it matches FDG's existing "tariff and settlement profile" direction in FEIS-SOLAR-0004.
3. **Peak sun hours for the Philippines.** Manila 4.8, Cebu 5.2, Davao 4.5, Northern Mindanao 4.8, Iloilo and Bacolod 5.0 hours per day. [observed: /solar-compliance/philippines]. The page cites no source for these figures [observed], so FDG does not use them as constants. They are regional figures, not site-specific irradiance.
4. **System cost reference.** PHP 45,000 to 65,000 per kWp installed. [observed]. The page cites no source, so FDG does not use it as a constant.
5. **String sizing.** Cold-temperature Voc and hot-temperature Vmp checks against the inverter window, separate coefficients, mounting-dependent cell-temperature adders. [observed: /tools/string-sizing-calculator]. This is consistent with the checks already required by [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0003 - Solar Calculation Kernel Data Contract and Acceptance Tests|FEIS-SOLAR-0003]] sections 10 and 11.
6. **Philippines grid design notes.** PEC (stated as based on NEC 2008), anti-islanding disconnect within 2 seconds, earthing bonded to the building system, export capacity limited by service entrance. [observed: /solar-compliance/philippines]. These are SurgePV's statements, not authority; FRCIM remains the authority for FDG.

### 7.1 Differences between SurgePV's Philippine pages (as read on 2026-12-05)

FDG takes its constants from primary sources only. The pages may have been written at different times.

- **Payback.** The ROI page's opening gives a typical residential payback of 6 to 9 years, its four worked examples give 3.7 to 4.7 years, and its FAQ gives 4 to 6 years. [observed: ROI calculator page]
- **Retail-rate range.** The ROI page gives Meralco residential as PHP 10.50 to 11.50 per kWh; the compliance hub's bill-component table totals about PHP 9.50 to 10.50. [observed]
- **Net-metering cap.** The compliance hub lists industrial customers "up to 1 MW as of April 2026". The ERC guide (updated 2026-11-30) says the DOE advisory covers systems up to 100 kW and that 1 MW belongs to a separate distributed-energy route. [observed]
- **Credit forfeiture.** The hub says unused credits at the end of the settlement period "may be forfeited". The ERC guide says not to assume any annual cash payout and to model banking and rollover from the actual agreement. [observed]
- **Export rate as a fixed number.** The ROI page uses a fixed export value (PHP 5.50) in its examples; the ERC guide says not to quote a fixed PHP per kWh credit from the guide and to model from the real bill. [observed]
- **Sources.** The ERC guide says which primary sources it could not open (the ERC resolution register, the Official Gazette and some ERC announcements), so some of its points rest on announcements. [observed]

FDG did not determine when each page was written. The ERC guide is the more cautious, so FDG starts from it and checks every Philippine rule against the primary source before use.

## 8. Content, SEO and lead-generation strategy

- **Scale.** About 1,300 indexed URLs in the sampled sitemaps, plus the blog and eight translated sites. Content types: glossary (about 400 terms), comparison pages ("X vs SurgePV", "Aurora vs HelioScope", "vs PVsyst"), "alternatives" pages, migration guides from other tools, "best software" lists, reviews, author pages, country compliance hubs, and a 36-item free tool collection. [observed: sitemaps, /tools]
- **Pattern.** Free tools and compliance guides attract search traffic; each ends in a "Book Free Demo" block. Pages carry author and editor bylines, "last updated" dates, a regulator line, FAQ sections and internal links to neighbouring guides. [observed]
- **Philippines coverage.** A dedicated Philippines section: hub, seven guides (Certificate of Compliance, CFEI, the DOE 10-day mandate, electric cooperatives, ERC net-metering rules, REC ownership, LGU three-day permit), utility pages (Meralco, VECO, Davao Light) and city pages (Manila, Cebu, Cagayan de Oro), plus the ROI calculator. [observed: sitemap paths]. Southern Leyte or Eastern Visayas coverage was not found. [observed: no match for "Leyte" in captured pages]
- **Editorial standards page and transparency.** The site has an editorial-standards page and its recent guides disclose what was and was not verified. [observed: sitemap path /editorial-standards, ERC guide text]. [inferred] FDG can adopt the same practice at low cost.
- **Traffic, rankings, conversion rates.** [unknown]. Nothing on the site states them.

## 9. What remains unknown

- Product internals: yield engine and weather source, equipment database size and update process, imagery vendor and country coverage, accuracy measurements, offline behaviour, mobile support, API or integrations, data export formats beyond the PDF/DXF mention.
- Whether the product includes the Philippine rate data (Meralco, VECO, Davao Light) that the ROI page describes.
- Customer evidence: none is published by design.
- Whether the listed prices include the Black Friday offer.
- Content on the remaining 1,200 or so pages (blog, glossary, reviews, comparisons, translations).

These need a demo or a longer capture. Do not create a demo request or account without Francis's approval.

## 10. Capture log

| Item | Value |
|---|---|
| Capture date | 2026-12-05 |
| Method | HTTPS GET, browser-like user agent, one-second spacing, robots.txt respected |
| Pages fetched / reviewed | 22 fetched; about 17 reviewed (see section 2 for the list not reviewed) |
| Raw text | Held only in a session scratchpad; not committed (paraphrase-only rule) |
| Verifications performed | One arithmetic re-computation (Philippines worked example 1); one cross-page comparison of Philippines claims |

> **Wording reviewed 2026-12-27.** Statements about named companies and people were checked against the FDG legal line and reworded where needed. The change list is in [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]].
