---
id: FEIS-SOLAR-0009
title: SurgePV Gap Analysis and FDG Solar Update Roadmap
status: Research Source Analysis / Proposed Backlog (not approved scope)
classification: External Product Benchmark, Derived Recommendations
owner: FEIS Solar Energy Intelligence
created: 2026-12-05
depends_on: FEIS-SOLAR-0008
change_policy: Additive only; preserve all existing FDG Solar knowledge
---

# FEIS-SOLAR-0009 — SurgePV Gap Analysis and FDG Solar Update Roadmap

## 1. Purpose, inputs and honesty limits

This document compares what SurgePV publicly states ([[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0008 - SurgePV Benchmark and Evidence Register|FEIS-SOLAR-0008]]) with what FDG Solar Visayas already specifies, and proposes a small, ordered backlog. It is a proposal for the implementation owner, not approved scope, and it assigns no release number (consistent with the version rule in [[Projects/Active/AI/FDG Practical Calculators/FDG Solar/FDG_Solar_Visayas_Project_Index|the project index]]).

Two limits shape every conclusion:

1. **FDG's current implementation is not verified here.** The last connected review (2026-10-04, repository guinoome/fdgsolar-visayas) found the public calculator was a lead-capture form that simulated a result, with no real calculation logic ([[Projects/Active/AI/FDG Practical Calculators/FDG Solar/FDG_Solar_Visayas_Future_Upgrade_Handover|Future Upgrade Handover]] section 2). This session did not inspect the repository or the live site. The "FDG current" column below therefore means "FDG specification", not "FDG shipped". Re-check the repository before scoping.
2. **SurgePV's product was not used.** All SurgePV capability statements come from marketing and educational pages. Several are hedged by SurgePV itself ("confirm in your edition").

Existing FDG knowledge already covers most of what a design-software benchmark would suggest: a deterministic calculation kernel, string and MPPT validation, battery sizing, BOM, labor and pricing rules, financial model, scenario and revision integrity, immutable proposal snapshots, off-grid mode, tariff templates and provenance ([[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0003 - Solar Calculation Kernel Data Contract and Acceptance Tests|FEIS-SOLAR-0003]], 0004, 0005). Following the reuse-before-create rule, this analysis adds only what is new and does not restate the kernel.

## 2. Capability matrix: SurgePV vs FDG specification

Status key: **Covered** = already specified by FDG; **Partial** = specified but narrower; **New** = not in FDG knowledge; **Ignore** = not relevant to FDG's market.

| Capability | SurgePV (public claim) | FDG specification | Verdict |
|---|---|---|---|
| Bill-to-system-size estimator without signup | Free tools, no login | Handover section 7: result before contact capture | Covered |
| Deterministic kernel with typed units, versions, provenance | Not stated | FEIS-SOLAR-0003 sections 2, 3, 23 | Covered; FDG stronger on paper |
| Hourly annual shading simulation and sun path | 8,760-hour simulation, sun path, irradiance maps | Shading is a later work package (handover section 8, items 6 to 7) | Covered, later |
| Roof model from imagery with AI assist | Yes, with mandatory designer review | Manual roof polygon first; 3D later | Partial; AI roof detection is Ignore for now (see 4.1) |
| Loss map (soiling, mismatch, wiring, temperature, clipping) | Yes | Kernel section 16 loss chain | Covered |
| P50/P90 yield | Presented, with caveats | Not specified | New (low priority; needs a defensible irradiance dataset) |
| NPV, IRR, LCOE, payback, discounted payback | Yes | Kernel section 21 | Covered |
| Degradation, rate escalation, inverter replacement, O&M | Listed as items the simple formula omits | Kernel section 21 inputs | Covered |
| Storage modes gated by tariff type and system type | Four modes, six metering arrangements | Dispatch, tariff/settlement, essential load (0004, 0005) | Covered; the "gating" rule is a useful UI pattern (New as a pattern) |
| Electrical: stringing, SLD, cable and protection | Stated, exports to be confirmed in demo | Electrical graph, SLD/3LD, cable routes (0004) | Covered |
| Branded web and PDF proposals, multilingual | Yes | Proposal snapshots, localization (0004, 0005) | Covered |
| Clara-style AI assistant | Yes, scope unpublished | Explainability, impact trace, constraint inspector (0004); predictive extension fenced off by kernel section 25 | Covered; FDG's version is more constrained, which is correct |
| Sales CRM | Not built; partner product, no sync | Handled by FWAIS and FBIS | Ignore as a feature |
| Country compliance library with per-utility and per-city guides | Large content library | FRCIM is the authority; no public content library specified | **New** (content, not calculation) |
| Free calculator collection as SEO lead magnets | 36 tools | Marketing HQ and launch engine describe calculators as lead magnets | Partial (see 3) |
| Visible regulatory "last verified" date, author, source caveats | On newer guides | Provenance exists for calculations, not yet for public regulatory content | **New** |
| Seat-based SaaS pricing | Per user per year | Not applicable to FDG's model (installer-led, Visayas) | Ignore |
| SOC 2 and ISO 27001 posture | Self-reported, in progress | FSIS governs | Ignore as a feature |

## 3. What this benchmark actually adds for FDG

Four items are genuinely new relative to the existing registers. Everything else is already specified.

1. **Regulatory content with visible evidence status.** SurgePV's most careful Philippine pages state the check date, what primary sources could not be opened, and which claims remain at announcement level. FDG can apply the same discipline to its calculator: every Philippine constant (peak sun hours, tariff, export rate, net-metering cap) carries source, check date and approval status, which extends kernel section 20 (pricing provenance) to regulatory and tariff data.
2. **The two-rate rule as a guarded default.** Self-consumed energy is valued at the avoided retail rate; exports at a separate generation-only credit, modelled from the customer's actual bill, with no fixed PHP figure hard-coded. SurgePV's own pages show how easily this goes wrong (see section 5).
3. **Tariff-gated option logic.** Which storage strategies are offered depends on whether the tariff is flat or time-of-use, and on whether the system is on-grid, hybrid or off-grid. A flat tariff offers only backup strategies. This is a small rule with a large effect on avoiding meaningless options in the UI.
4. **Free tools as a structured lead engine.** Many small single-purpose calculators, each ending in one clear call to action, with a hub page. FDG already has this as marketing strategy; the new information is the specific inventory of what SurgePV offers (see 4.3).

## 4. Challenge section: where SurgePV's approach may not fit FDG

4.1 **AI roof detection and cloud 3D.** SurgePV leans on imagery coverage and AI geometry, then immediately tells users to verify on site. In the Visayas, imagery freshness and resolution are [unknown] and a wrong roof model can undermine a quote. A manual roof polygon plus a survey checklist is cheaper, works offline and is more defensible. Recommendation: do not pursue AI roof detection until FDG has measured geometry error on a sample of local roofs. Paid imagery or AI APIs would need a cost flag.

4.2 **Demo-gated product.** SurgePV hides the product behind a booked demo and has no self-service trial. That suits a sales-led SaaS with seat pricing. FDG's calculator is meant to deliver value first and capture the lead second (handover section 7). Copying the demo wall would reduce, not increase, public usefulness.

4.3 **36 tools is a content strategy, not an engineering one.** SurgePV's tool list (read by name from the sitemap; only four tools were opened) includes many single-purpose calculators (wire size, voltage drop, conduit fill) and some that appear unrelated to solar (UPS, PC power supply, HVAC). Judged by name only, a handful serve an FDG installer or homeowner. Building many shallow tools dilutes the single kernel principle (one calculation authority). Recommendation: build projections of the kernel, not separate calculators with their own formulas.

4.4 **Generic US-centric presets.** The free tools default to US states, cents per kWh and NEC temperature adders, and the Philippines tool is a worked-example article rather than a configurable tool. Their Philippine peak-sun-hour numbers are rounded regional figures without a cited source. FDG should not inherit them. Southern Leyte and Eastern Visayas, FDG's market, are not covered by SurgePV at all.

4.5 **Cloud-first architecture.** SurgePV is a cloud product with login, SSO and multi-tenant concerns. FDG's principles are local-first, offline-capable and provider-replaceable. Offline site survey is already a kernel acceptance test. Treat SurgePV's cloud model as a counter-example to evaluate, not a template.

4.6 **P50/P90 and "bankable" language.** SurgePV itself notes that a typical meteorological year does not by itself establish P50. For residential and small commercial quoting in the Philippines, probabilistic yield has little decision value compared with getting the tariff and self-consumption right. Defer.

4.7 **Marketing numbers are not performance evidence.** Payback ranges, "30 minutes from roof to contract" and similar claims are vendor claims. None were tested.

4.8 **Do not seed FDG constants from SurgePV pages.** Section 5 lists contradictions on those pages.

## 5. Defects and contradictions in SurgePV's Philippines content (use as test cases)

These are useful for FDG's own quality gate, not just as warnings.

| Contradiction on SurgePV's pages | Why it matters for FDG | Proposed FDG test |
|---|---|---|
| Headline payback 6 to 9 years vs worked examples of 3.7 to 4.7 years | A headline not derived from the formula it sits above | Any headline figure shown to a customer must be generated from the same kernel run as the detail |
| Retail rate PHP 10.50 to 11.50 on one page, PHP 9.50 to 10.50 on another | Constants copied between pages drift | A tariff constant exists in exactly one governed place (kernel section 23 provenance) |
| Cap "up to 1 MW" on one page, 100 kW on a newer one | Programme limits are time-dependent | Regulatory limits are dated records with a check date and a stale-after threshold |
| Fixed export credit in examples vs "model from the actual bill" in the newer guide | A fixed number invites overstated savings | Export credit is a required input with a source, or the result is labelled estimated |
| "Credits may be forfeited" vs "do not assume a cash payout" | Unsettled rule | Credit settlement is a scenario option, not a hidden constant (kernel section 17 already requires this for no-export) |

## 6. Prioritised backlog (proposed, smallest valuable slices first)

Effort: S under a week, M one to three weeks, L over three weeks (single developer, rough). "Paid" means a paid service or API is needed. None of the items below needs a paid service unless noted. All Philippine rules and rates below are flagged for Francis's verification against primary sources (ERC, DOE, the distribution utility) before any number is used.

| # | Item | Value | Effort | Depends on | Paid? | Acceptance test |
|---|---|---|---|---|---|---|
| 1 | Kernel-first calculator: bill in, system size, savings, BOM out, using the existing kernel specification | Replaces the stub that promises exact sizing but computes nothing | M to L | Handover first work package | No | FEIS-SOLAR-0003 tests A to E and J pass; result returned before any contact form |
| 2 | Two-rate savings rule: avoided retail for self-consumed, separate export credit for exports, export credit required input with source | Prevents the overstated-savings error SurgePV warns about | S | Item 1 | No | Fixture: same inputs with retail used for exports produces a different, flagged result; missing export credit yields an ESTIMATED label |
| 3 | Dated, sourced regulatory and tariff data records (utility rates, peak sun hours, net-metering cap, settlement rule) with check date and approval status | Stops constant drift; supports audit | M | Item 1; FRCIM source list | No | Stale or unapproved record blocks an "exact" label; each shown constant displays source and date |
| 4 | Tariff-gated and system-type-gated option list for storage strategies | Hides meaningless options | S | Dispatch spec (0004) | No | Flat tariff offers only backup strategies; time-of-use offers all; off-grid offers critical-load only |
| 5 | Peak sun hours by FDG market area, from a cited free dataset, replacing rounded regional averages | Better yield for Cebu and Southern Leyte | M | Item 3 | No (free datasets first) | Result differs by site; dataset version stored; source cited in the result |
| 6 | Multi-year cash-flow table with degradation, tariff escalation and one inverter replacement | Makes payback honest; SurgePV lists all as omissions of the simple formula | M | Items 1 to 3 | No | Fixture: results equal a hand-computed 25-year case within tolerance |
| 7 | Result-page assumptions panel and "what this does not model" list | Matches SurgePV's strongest trust pattern | S | Item 1 | No | Every output shows assumptions, version and unmodelled factors |
| 8 | Small set of calculator projections (system size, bill-offset, payback, string check, battery size) as views over the kernel with a hub page | Lead magnets without a second formula source | M | Items 1 to 7 | No | A test asserts each view calls the kernel; changing a kernel constant changes every view |
| 9 | Public regulatory guide pages for FDG's utilities (Visayan Electric, Southern Leyte coverage) with "last verified" stamps | Search traffic where SurgePV has no Eastern Visayas content | L | Item 3; FRCIM review | No | Each page lists primary sources opened, date, and unresolved items |
| 10 | Manual roof polygon and panel packing | Step toward design surfaces | L | Items 1 to 3 | No | Kernel roof-capacity tests (section 14) |
| 11 | P50/P90 | Low value for FDG's segment | L | Reliable irradiance dataset | Possibly | Defer; not recommended now |
| 12 | AI roof detection | High risk, uncertain local accuracy | L | Measured local accuracy | Likely (imagery or AI API) | Defer; requires a cost review first |

Recommended first slice: items 1 and 2 together. They can be completed and tested without any other backlog item and fix the largest known risk, a calculator that promises exact sizing and savings but computes neither.

## 7. Parity, differentiators, ignore list

- **Parity** (needed to look credible against SurgePV): bill-to-size estimate without signup, savings with both rates, assumptions shown, payback with degradation and escalation, a visible limitations list.
- **Differentiators** (where FDG can be better): offline-first; local Visayas utility and site data with dated sources; typhoon and wind-load considerations in layout and mounting (SurgePV's pages read did not address this; the claim is limited to the pages captured); price-missing and unit-integrity gates; immutable accepted-proposal records; a single kernel feeding every view.
- **Ignore for now:** seat-based subscription packaging, demo-gated access, CRM, SOC 2 and ISO positioning, US NEC-specific tools, UK, India and Australia tools, non-solar calculators (PC power supply, HVAC, UPS), translations beyond what FDG's customers need.

## 8. Philippines-specific items flagged for Francis to verify

None of these was verified in this work; they come from SurgePV's pages or FDG's own kernel notes.

1. Current net-metering capacity cap and which route applies above it. SurgePV's pages disagree (100 kW vs 1 MW).
2. The export-credit method and the settlement and rollover terms in the signed distribution-utility agreement, per utility.
3. Whether the DOE ten-working-day processing advisory is still in force and its exact terms.
4. Current Visayan Electric and Southern Leyte cooperative retail rates and generation components. SurgePV's rate tables are approximate and cite no source.
5. Typhoon and wind-load requirements for mounting in Cebu and Southern Leyte. Not covered by the pages captured.
6. The Philippine Electrical Code edition in force and how it constrains design.
7. FDG's own installed-cost, labor and pricing constants (the progressive labor model in the kernel is FDG's own and was not changed here).

## 9. Risks and cost flags

- Treating a competitor's marketing as a specification would import errors (section 5).
- Backlog items 11 and 12 may require paid data or APIs. No paid service is recommended here; costs would need Francis's approval first.
- All items depend on the implementation repository, which this session did not read.
- SurgePV's site changes frequently (a promotional banner was already stale on the capture date). Re-capture before relying on any figure.

## 10. Open questions for the implementation owner

1. Is the live calculator still the lead-capture stub described on 2026-10-04, or has the kernel work package begun?
2. Which collaborator owns the calculation-kernel work package (to avoid overlapping another active package)?
3. Where should public regulatory content live, and who reviews it (FRCIM)?

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/00_Solar_Energy_Intelligence_Master_Index|Solar Energy Intelligence Master Index]] → this document
