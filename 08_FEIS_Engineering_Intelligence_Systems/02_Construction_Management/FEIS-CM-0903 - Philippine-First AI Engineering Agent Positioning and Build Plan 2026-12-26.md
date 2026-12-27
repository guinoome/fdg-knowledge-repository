---
title: "FEIS-CM-0903 — Philippine-First AI Engineering Agent, Positioning and Build Plan"
document_id: FEIS-CM-0903
version: 1.5
corrected: 2026-12-27
created: 2026-12-26
author: FDG — Founder-directed
status: Draft (Founder-requested)
approval: Pending founder decisions in §16
pinned_commit: 5270073
---

> **Purpose.** Design an FDG AI engineering agent for the Philippine market that enhances the Nova Flex pattern ([[FEIS-CM-RSCH-0003 - Nova Flex Full-Stack Engineering Agent Public-Information Analysis and FDG Positioning 2026-12-26|FEIS-CM-RSCH-0003]]) where that pattern does not reach. Nova Flex is a horizontal AI drafting and design product that says it covers all countries and shows a Dubai example. FDG's PH product is a vertical slice first — mobile, bilingual, PHP-priced, built on Philippine codes and authorities — then widens.

> **Relationship to the FDG stack.** This design builds on the long-standing FDG architecture ([[FEIS-CM-0902 - FDG Project Operations OS Complete Detailed Blueprint|FEIS-CM-0902]], [[../../11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-003_FDG_First_Payout_Commercial_Validation_Portfolio|FBIS-BP-003]], [[../../16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001]]) and the discipline kernels (FEIS Solar, FEIS QTO, FEIS MEP, FEIS Construction Management, FMIS, FWIS, FBPOIS).

> **Legal-line discipline.** PH professional-review workflow must be designed in from the start, not bolted on. Every drafted deliverable passes through a PRC-licensed professional before it is used for a permit or construction. FDG never lets an AI output present itself as professional work. Red lines in [[../../13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]] and release gate in [[../../13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]].

> **Not verified.** Code citations, authority and form names, and market conditions in this draft were written from general knowledge and have not been checked against current official texts. A PRC-licensed reviewer must confirm them before anyone relies on them.

## 1. Executive summary

**What FDG builds in V1.** An AI design assistant for the first FDG paying customer in the Philippines, focused on one building type and one authority package per release, delivered as a mobile-first Android app with an optional Windows desktop viewer. It takes a brief or an architect's drawing (DWG/PDF or photo), produces the MEP drawings, the calculation books, the schedules and the Philippine authority forms ready for a licensed engineer to review, sign and submit.

**Why Philippines first.** Nova Flex says it covers projects in all countries and drafts to "all local codes", and it charges in US dollars (rupees for India). Its public pages, as viewed on 2026-12-26, name no Philippine code, offer no Filipino and disclose no mobile app. FDG has not tested how it handles a Philippine project, so FDG must not assume it cannot. FDG's bet is depth: Philippine codes and authority forms, Filipino and Cebuano, Android and offline field use, local payment and local reviewers, building on the Southern Leyte and Eastern Visayas ground in [[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0009 - SurgePV Gap Analysis and FDG Solar Update Roadmap|FEIS-SOLAR-0009]]. Test the bet with customers first.

**First paying customer target.** A small design practice or Class-C PCAB contractor in Southern Leyte or Cebu Metro, delivering one complete MEP permit package for a 150-250 m² residential building in under one week, for a project of PHP 2-6 million total cost, with the engineer's PRC seal applied after their review.

**Three-month horizon.** Ship the kernel for the Philippine Plumbing Code on Android with offline draft creation, local IFC viewer in a WebGPU browser, GCash subscription at PHP 499/mo, and a documented review-and-seal workflow with at least one PRC-registered Master Plumber and one PRC Sanitary Engineer on the review panel. Then widen: electrical (PEC 2017), then fire (RA 9514), then structural (NSCP 2015), then HVAC.

## 2. The opportunity Nova Flex leaves open

| What Nova Flex's public pages show | What FDG would do |
|---|---|
| US dollars through Stripe; rupee prices for India | **PHP via GCash, Maya, InstaPay, PESONet**; Stripe USD only for export customers |
| Windows app (not yet listed) and a web application | **Android first** (field use); Windows as a reviewer station; a WebGPU browser model viewer for anyone |
| English + 17 other locales, **no Filipino** | **Filipino + English** in V1; Cebuano in V2 for Visayas/Mindanao; Ilocano, Hiligaynon and Waray later |
| US, Saudi and UK codes named; says it covers all local codes | **PH codes first** (NSCP, PEC, PPC, RA 9514, PD 1096, BP 220, Philippine Green Building Code); US and Saudi as later options |
| DEWA / Dubai Municipality / Dubai Civil Defence forms | **LGU building permit, BFP FSEC/FSIC, DOE, ERC net-metering, LWUA/local water district, DENR ECC, DHSUD, barangay clearance, DPWH right-of-way** — with LGU-specific variants, because PH LGUs each have their own forms |
| US LLC with Stripe as MoR | **Philippine entity** (sole proprietorship, OPC or small corporation) + BIR-compliant invoicing, VAT-exempt where applicable, withholding handled |
| A licensed engineer or architect signs | **PRC-licensed professional** signs; PCAB-registered contractor executes; all PRC numbers recorded on every deliverable |
| No field features disclosed | **Field inspections, work orders, punchlists, QA/QC** designed or prototyped in FBPOIS and FWIS; this product plugs into them |
| One Dubai villa sample | Multiple PH worked examples per archetype (single detached, duplex, townhouse row, small commercial, barangay health station, pump house) |
| Windows app not yet listed in the Microsoft Store (2026-12-26) | Android first; FDG's own product does not exist yet |

None of this requires copying Nova Flex. The architectural ideas we adopt (agents layer, skills, rules, plugins, connections, BYO AI, open file formats, "assumptions shown, unchecked never passed") are a common agent pattern and are already present in the FDG multi-collaborator intelligence system ([[../../21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-INST-001 - Collaborator Operating Instructions by Surface (Claude Chat, Claude Code Cloud, Claude Code Local)|FMCIS-INST-001]]).

## 3. Target segments (who it is for)

Ordered by likelihood of becoming the first paying customer.

| # | Segment | PH scale | Pain FDG solves | Why they buy |
|---|---|---:|---|---|
| S1 | **Solo PRC-registered engineer or architect in private practice** (civil, sanitary, mechanical, electrical, master plumber) | Not measured | Time spent on routine drafting for LGU permits | A low monthly price against the cost of outsourced drafting; test in interviews |
| S2 | **Class C / Class B PCAB-registered small contractor** | Not measured | Design-and-build proposals need MEP packages; outsourcing is costly | Internal MEP package production for bidding and permit, under their engineer's seal. |
| S3 | **LGU building and engineering office** | Every city and municipality | Reviewing packages, re-drafting as-builts, checklist completeness | FDG produces a checklist-aligned submittal, their engineers approve. |
| S4 | **Government consultant** (DPWH, DepEd school building program, BFP review) | Thousands of engagements | Repetitive compliance work on standardized building types | Templates for DepEd standard school, barangay health station, PNP station. |
| S5 | **Electrical cooperative / local water district engineering team** | Electric cooperatives and water districts | Connection applications, service drops, tank design | Pre-filled forms with calculation back-up. |
| S6 | **Design firm in Metro Manila / Cebu Metro** (10-50 engineers) | Not measured | Non-standard projects require more model-level work; team collaboration | Pro tier with shared standards, title blocks, PRC-number library. |

The first FDG paying customer is a composite of S1 and S2: a Master Plumber or Sanitary Engineer in Southern Leyte / Leyte / Cebu Metro, with a few PCAB-C contractor clients, moving from outsourced MEP drafting (its cost to be learned in interviews) to doing it in-house on FDG. See [[../../11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-003_FDG_First_Payout_Commercial_Validation_Portfolio|FBIS-BP-003]] for commercial validation portfolio steps.

## 4. Philippine authorities and codes

### 4.1 Authorities V1 must cover (in order of release)

| Phase | Authority | Deliverable |
|---|---|---|
| V1a | **LGU Building Official** (per PD 1096 IRR; each LGU has its own forms) | Building permit application forms, Line and Grade, zoning compliance, plans and specifications, structural analysis, MEP, electrical, mechanical, sanitary, locational clearance |
| V1a | **Barangay** | Barangay clearance (simple form) |
| V1a | **Local Health Office** (city or municipal) | Sanitary or plumbing permit application before work starts, approval of the sewage disposal plan before construction, a check of the application sent by the Building Official, the soil test for a leaching field, and the operational permit before discharge |
| V1b | **BFP (Bureau of Fire Protection)** | FSEC (Fire Safety Evaluation Clearance, pre-construction) and FSIC (Fire Safety Inspection Certificate, pre-occupancy); includes fire alarm/sprinkler/egress plans and calculation books |
| V1c | **Local Water District / LWUA / private utility** | Water service application, demand calculation, meter sizing, tank/booster sizing |
| V2a | **Electric Cooperative / DU** (Meralco, Visayan Electric, Davao Light, Panay Electric, CEBECO-III etc.) | Service connection application, load letter, panel schedules, SLD |
| V2b | **DOE / ERC** (for solar grid-tie customers) | Net-metering application, any ERC or DOE certificate the current rules require (confirm the rule), solar PV system drawings |
| V2c | **DENR** | ECC or CNC for environmentally critical projects |
| V3  | **DHSUD** (formerly HLURB) | Subdivision and condominium project approvals (BP 220, PD 957) |
| V3  | **DPWH** | Right-of-way / drainage-into-national-road permits |
| V3  | **NTC** | For smart-building / telecom structured cabling |

An LGU's building-permit forms vary; the agent must support a templating system where each LGU is a profile. Start with **Southern Leyte**, **Cebu City**, **other Metro Cebu and Cebu Province cities** (for example Mandaue, Lapu-Lapu, Talisay) and **Quezon City** as a national comparator.

### 4.2 Codes V1 must apply

| Code | Governing | V1? |
|---|---|---|
| **PD 1096** — National Building Code of the Philippines (NBCP), 1977; IRR 2004 | DPWH, LGUs | V1 |
| **NSCP 2015** — National Structural Code of the Philippines (ASEP) | For structural analysis | V1b |
| **PEC 2017** — Philippine Electrical Code | PRC Electrical Engineer | V2a |
| **Revised National Plumbing Code of the Philippines (1999)** | PRC Sanitary Engineer / Master Plumber | **V1a** (first discipline) |
| **PD 856** — Code on Sanitation, Chapter XVII, 2021 rules (DOH Department Circular 2021-0240), and **DOH AO 2019-0047** on septic tanks | DOH, Local Health Office | **V1a** |
| **RA 9514** — Fire Code of the Philippines 2008, IRR 2019 | BFP | V1b |
| **BP 220** — Rules and Standards for Socialized and Economic Housing | DHSUD | V3 |
| **Philippine Green Building Code 2015** | DPWH | V2 (optional) |
| **BERDE** — green building rating (local) | PhilGBC | Optional add-on |
| **NSCP wind maps** — design wind speed by location and occupancy | For structural | V1b |
| **NSCP seismic zones** — Zone 4 for most of the country, Zone 2 in a few areas (confirm per site) | For structural | V1b |

### 4.3 Specific calculation and sizing kernels for PH-first (ordered by first release)

1. **Plumbing demand, fixture units, water tank and booster sizing** — Philippine Plumbing Code. Addresses the universal PH need for ground + roof tank + booster because municipal pressure is unreliable.
2. **Septic tank and biological treatment** — because most PH residential and small commercial lots have no sewer connection; follow DOH and LGU septage guidelines.
3. **Stormwater and rainfall intensity** — PAGASA RIDF curves for the nearest station; inlet, pipe and soakaway sizing.
4. **Lighting and small-power layout** — PEC 2017 and NBCP occupancy load; one-line diagram at service entrance; demand factor.
5. **Fire alarm and portable extinguishers** — RA 9514 IRR occupancy classifications; fire alarm panel sizing, zone layout, exit signage, portable extinguisher count and classification.
6. **Means of egress** — NBCP + RA 9514; occupant load; corridor and exit widths; travel distance.
7. **Residential and small-commercial HVAC load** — split system defaults; ventilation rates per NBCP and fire code; psychrometric.
8. **Reinforced concrete small-member sizing** — ACI 318 adopted via NSCP 2015 Chapter 4; wall footings, beams, slabs for one-storey and two-storey.
9. **Typhoon wind loads** — NSCP 2015 wind maps; purlin and fastener spacing; roof pullout; door and window wind loads.
10. **Seismic lateral loads** — NSCP 2015 ELFP for simple regular structures.

Each kernel has a single implementation that every downstream renderer draws from. This follows the **one calculation authority** principle recorded in the FEIS solar and QTO benchmarks ([[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0008 - SurgePV Benchmark and Evidence Register|FEIS-SOLAR-0008]] §4, [[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0009 - SurgePV Gap Analysis and FDG Solar Update Roadmap|FEIS-SOLAR-0009]] §5).

## 5. Philippine-specific design realities

Design constraints that any PH-first MEP agent must handle from day one:

- **Typhoons.** Design wind speed depends on location and occupancy category; take it from the current NSCP wind maps for each site. Roof uplift and fastener spacing are life-safety decisions.
- **Seismic.** NSCP puts most of the country in seismic Zone 4, with Zone 2 for a few areas including Palawan; confirm for each site. Design base shear and detailing follow the current NSCP regardless of building size.
- **Flood zones.** PAGASA, DPWH, Project NOAH. Finished floor level above design flood level; backflow preventers on drainage lines.
- **Power outages** are common in many areas. Ground tank, booster, roof tank, generator and solar backup is a usual residential water and power pattern.
- **Water pressure** from local water systems is often low or unreliable. Size pumps from the measured or utility-stated pressure.
- **Sewage.** Most LGUs have no sewer network. Septic tank + leaching field or STP is standard. Design cannot assume municipal sewer.
- **High humidity** all year. Mold, corrosion and ventilation are first-order design decisions, not refinements.
- **Volcanic-ash and tephra risk.** Luzon especially. Roof load capacity and air intake filtration.
- **Termites and pest.** Tropical zone. Soil and timber treatment requirements apply (confirm the governing rule with the reviewing engineer).
- **Barangay-level work.** The informal first review is the barangay clearance; the agent must produce one.
- **LGU form variance.** No single national permit form; every LGU rebrands the DPWH template and adds its own checklists and requirements.
- **Language.** Clients, barangay officials and LGU inspectors read Filipino and local dialects; permit templates are English but conversation is Filipino/Cebuano.

Nova Flex's public pages, as viewed on 2026-12-26, do not discuss these Philippine conditions.

## 6. Platform and client choices

### 6.1 First-wave clients (ship V1 on these)

- **Android phone / tablet app** (primary surface, aligns with the existing FEIS Master Plumber Android app and the FBPOIS pre-opening Android app): capture brief by typing, voice (Filipino + English), photo of lot and architect's hard copy; local sketch; render drawings offline; sync when online; upload to the review workspace. Target devices: Android 11+, 4 GB RAM, no graphics card required for 2D.
- **Progressive Web App** at an FDG Projects host (not `main` branch; a branch-only or private repository is fine): reviewer station for engineers; model viewer with WebGPU where the device supports it.
- **Windows desktop app** — V2 only, and only if a signed first paying customer needs it. A desktop-first posture is the thing we are not copying.

### 6.2 File formats
- Produce: PDF (sealed by engineer), DWG, DXF, IFC. 
- Read: PDF, DWG, DXF, IFC, photo (JPEG/HEIC), architect's PDF with embedded drawings.
- No `.rvt` in V1 — same as Nova Flex, which has it on the roadmap.

### 6.3 Offline
- Capture always works offline.
- Review always works offline on the cached project.
- AI drafting requires network; the queue holds drafts until the user is online.
- Memory and skills live locally per user profile and sync when online.

Pattern reference: the FBPOIS pre-opening Android app for the offline-first and in-app-update route.

## 7. Agent architecture

FDG uses a project-lead and discipline-specialist agent pattern, which Nova Flex's documentation also describes, applied to the Philippine context from the first commit.

### 7.1 Roles

- **Project lead** — sequences the LGU permit path, knows what each PH authority wants and in what order; reads the LGU profile, assigns disciplines, holds the federation review at submittal time.
- **Discipline specialists** — one per PH-covered discipline (Plumbing, Fire, Electrical, Structural, HVAC, Site). Each specialist owns PH-local constraints for its discipline (code citations, authority form fields, standard details).
- **Reviewer** — the human PRC professional. Reviews, redlines, seals and submits. The AI never claims to be the reviewer.
- **Field runner** — collects on-site measurements, photos, lot survey points; adds them to the project.

### 7.2 Customize layer (same shape as Nova Flex)

- **Rules** — PRC number, firm name, LGU, default Fire Safety Officer, preferred title block, drawing standards.
- **Skills** — reusable natural-language task guidance per discipline per archetype (e.g. "Design PPC water demand for a 2-storey, 4-bedroom single-detached residence on a 150 m² lot in Southern Leyte").
- **Plugins** — bundles for a building archetype (e.g. "Barangay Health Station" bundle: skills + rules + connections to BHS standard drawings + local-health-office template).
- **Connections** — LGU document portals when they exist (most LGUs still require physical filing, so the connection is a standard PDF export with embedded form fields).
- **Providers** — BYO Claude Code, Google AI Ultra, ChatGPT; or FDG credits via a PH-priced plan.

### 7.3 Engineering stewardship (hard rules)

- Every drafted sheet carries a watermark: *"Draft for review by a PRC-licensed professional. Not for construction or filing until signed."*
- An assumption that the AI made is always listed on the title block in plain Filipino and English.
- A check that the AI did not actually run is never marked as passed.
- The PRC number and seal apply only after the reviewer explicitly accepts and signs.
- FDG writes its own acceptable-use rules against forged seals and stamps and against defeating life safety, and codifies them before release ([[../../13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]]).

### 7.4 Model routing and BYO AI

- Default: use the user's own Claude, ChatGPT, Gemini or Copilot subscription. FDG orchestrates, the user pays the model provider.
- Alternative: FDG credits at PHP rates, routed through Anthropic, OpenAI or Google. Priced in PHP and billed by GCash or card.
- Enterprise option: local LLM gateway (no token charge for the orchestration).

This mirrors Nova Flex's BYO strategy and is the single cleanest hedge against model-cost swings.

## 8. Pricing and payment

All prices are preliminary and subject to the founder decision in §16.

| Tier | PHP / month | Target | Credits | Projects | Storage | BYO AI? |
|---|---:|---|---:|---|---|---|
| **Free kernel** | 0 | Students, hobbyists, viewer-only | 0 | 1 | 100 MB on-device | — |
| **Solo** | 499 | Solo PRC engineer / small contractor, 1-3 projects/month | 500 | 5 | 2 GB | Yes |
| **Studio** | 2,499 | Design firm 5-20 engineers, 10-30 projects/month | 10,000 | Unlimited | 50 GB | Yes |
| **Enterprise PH** | custom | LGU, government consulting, electric coop | — | — | — | Mandatory for scale |

Payment:

- **GCash** and **Maya** first (widely used in the Philippines; adoption not checked).
- **InstaPay** and **PESONet** for direct-bank users.
- **BPI / BDO / Metrobank cards** second.
- **Stripe** (USD) for export customers who want to invoice from a US entity; or when FDG wants to sell outside PH.
- **BIR-compliant invoices.** Under the Ease of Paying Taxes Act (RA 11976) the invoice is the main sales document; an accountant confirms VAT status and withholding.

## 9. Language

Priority order:

1. **English + Filipino bilingual UI** — V1. Permit-form content stays English (because that is what LGUs expect); conversational UI, help, memory notes and watermarks are Filipino and English side-by-side.
2. **Cebuano / Bisaya** — V2, because Southern Leyte, Cebu, Bohol, Negros Oriental, Davao and large parts of Mindanao use it daily.
3. **Hiligaynon** (Negros Occidental, Iloilo, Capiz), **Waray** (Samar, Northern Leyte), **Ilocano** (Northern Luzon), **Kapampangan**, **Pangasinense** — V3.
4. **Other** — Nova Flex's 18 locales are not useful to the PH customer, so we do not pursue them until an export tier opens.

## 10. FDG ecosystem integration

| FDG system | How this product plugs in |
|---|---|
| [[FEIS-CM-0902 - FDG Project Operations OS Complete Detailed Blueprint|FEIS-CM-0902]] | This is the design sub-OS inside Project Operations OS; shares the project workspace and the agent stack |
| [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|FEIS-QTO]] | Takes the drafted drawings and runs quantity take-off for BOQ; materials and labor priced by local rate tables |
| [[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0009 - SurgePV Gap Analysis and FDG Solar Update Roadmap|FEIS-SOLAR]] | Solar PV kernel feeds the electrical discipline; shares the one-line and net-metering output |
| FEIS Master Plumber Android app | The existing Master Plumber Android app is the first discipline specialist and the first field app this product expands on |
| [[../../16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS]] | Takes the drafted design into construction and operation; evidence-to-clearance for inspections and acceptance |
| FWIS | Work orders for the contractor crew during construction; shift turnovers; field observations |
| FMIS | Facility maintenance once the building is operational |
| [[../../22_FDG_Audit_Intelligence_System/10_System_and_Software_Audit/FAIS-SSA-1001 - Evidence-First Software Defect Diagnosis and Minimal Repair Protocol|FAIS-SSA-1001]] | Defect protocol for the build; FSIS-0803 for security of the account/payment stack |
| [[../../21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-INST-001 - Collaborator Operating Instructions by Surface (Claude Chat, Claude Code Cloud, Claude Code Local)|FMCIS-INST-001]] | The operating rules for FDG collaborators (Codex, Claude Code) building this product |
| [[../../13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] | Release gate; no public paid release until the applicability matrix passes |
| [[../../13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]] | Red lines (R5 named-business statements; R3 PH personal data; R4 third-party drawings; R8 LGU and cloud terms) |
| [[../../12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]] | Security tests at release |
| [[../../12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804]] | Customer data breach prevention |
| [[../../11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-003_FDG_First_Payout_Commercial_Validation_Portfolio|FBIS-BP-003]] | First payout commercial validation: this product is a candidate first-payout line |

## 11. Review-and-seal workflow (the most important UX)

1. The engineer sets up their PRC number and the LGU default in **Rules**.
2. The engineer briefs the agent in Filipino or English, by voice or by typing. Example: *"Two-storey single-detached, 180 m², 4 bedrooms, lot 10×20 in Maasin, Southern Leyte. Plumbing only for now."*
3. The agent asks the required open questions and surfaces every assumption it made, with the clause of the code it follows.
4. The agent produces the drawings, the plumbing book, the fixture-unit schedule, the water-demand summary, the tank schedule and the LGU permit form.
5. The engineer opens each sheet on their phone or Windows laptop, redlines where needed, and either:
   - accepts with a seal, which adds the PRC number, firm stamp and the engineer's digital signature to the watermark area; the PDF is now sealed and the "Draft" watermark is replaced by the PRC seal; or
   - returns to the agent with specific corrections.
6. The sealed package goes to the LGU building office with the engineer's paper filing. The PDF carries the PRC number, firm registration, Fire Safety Officer where applicable, and the issue log.
7. The agent keeps the issue log and keeps each superseded version as a dated issue package.

This mirrors Nova Flex's "Issued for the engineer's review" posture but adds the PH-specific seal-and-submit step, which Nova Flex's public pages do not describe.

## 12. Minimum viable release (V1a)

Scope that FDG can reasonably ship first:

- One discipline (**Plumbing**), one archetype (**single detached residential, 1-2 storeys, up to 250 m²**), one LGU profile (**Southern Leyte, Maasin City** or a neighbouring municipality in agreement with the first customer), Filipino + English, GCash payment, Android app with a PWA reviewer surface.
- Drawings: P-001 General notes, P-101 Ground floor water supply, P-102 First floor water supply, P-201 Ground floor drainage, P-202 First floor drainage, P-301 Water supply riser, P-302 Drainage and vent riser, P-401 Water tank and pump room, P-402 Drain connections at manholes, P-501 Plumbing schedules. (10 sheets, a usual plumbing set.)
- Calculation book: cold-water demand, hot-water demand, tank sizing, pump sizing, septic sizing, drainage and vent sizing, stormwater.
- Form: the Maasin (or chosen LGU) building-permit sanitary section, filled in.
- Seal and submit workflow with at least one PRC-licensed Master Plumber or Sanitary Engineer on the review panel.
- Acceptance: one permit filed with a real client, accepted by the LGU, built on site, with photos of the completed installation.

This is the FBIS-BP-003 first-payout candidate. If it works, V1b adds Fire and V2a adds Electrical.

## 13. What V1 does not try to match

- Nova Flex's 38 free calculators — V1 is not a calculator SEO play. FDG already has calculators in FEIS and in the solar kernel; a consolidated calculator surface can come later as an FDG Projects page.
- Nova Flex's 24-category CAD block library — V1 ships with a small PH-appropriate CAD block starter (barangay-standard title block, local-manufacturer fittings, PEC-standard panel symbols) and grows by user contribution.
- Full IFC model generation of the whole building in V1. FDG V1 produces 2D DWG plus a minimal IFC for the plumbing network. Full-building IFC is a V2 target and only after a PRC architect joins the review panel.
- 18 locales. English + Filipino is enough to reach the PH first paying customer.
- Microsoft Store distribution. Android plus a browser-accessible PWA covers the first customer.

## 14. Business and legal posture

- **Entity.** A Philippine entity (OPC or small corporation) issues BIR-compliant invoices. For export, an FDG entity abroad may be added later. A foreign-only company would not fit, because BIR invoicing and the professional-review chain are in the Philippines.
- **Professional liability.** The AI output is a draft. The licensed professional's own insurance covers their work. FDG carries product liability for software defects; the reviewer carries professional liability for the design.
- **Data residency.** Store personal data of PH data subjects where the Data Privacy Act (RA 10173) and the NPC's rules allow. See [[../../12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]] and the subprocessor list we eventually publish.
- **Terms of service.** Use the usual document set: Terms, Privacy, Cookie Policy, Acceptable Use, Refund, Subprocessors, DPA, Data Requests, Third-party notices. Adapt to PH law and the NPC's requirements. FLIS-0602 is the release gate.
- **AUP.** Write FDG's own: no seal or stamp forgery, no defeating life safety, no reselling credits. Add PH-specific: no uploading another engineer's PRC seal; no using FDG to issue work that falsely claims PRC approval.
- **Pricing transparency.** VAT-exempt where applicable; show the PHP price with any tax line.
- **Refund policy.** 14 days unused, GCash reversal path, EU/UK not applicable yet (we are not selling there until an export tier opens).

## 15. Phasing and dates

Preliminary; each date is subject to founder approval and to the FDG P0 installation gate ([[../../03_Agentic Framework/FDG_PROJECT_START_SKILLS_SECURITY_GATE_2026-10-25|FDG-P0-SKILLS]]).

| Phase | Target month | Milestone |
|---|---|---|
| **D0** | 2027-01 | Founder decision on §16 open items. First-customer discovery interviews with two Master Plumbers or Sanitary Engineers in Southern Leyte / Cebu Metro. |
| **V0** | 2027-02 | Private alpha. Android app shell. GCash subscription plumbing. One archetype, one LGU, one discipline, no public release. |
| **V1a** | 2027-03 | Private beta with one real engineer and one real client project. First sealed package. |
| **V1a** | 2027-04 | First FDG paying customer. First permit filed and received by the LGU. |
| **V1b** | 2027-05 | Add Fire (RA 9514 IRR 2019), expand to Cebu Metro. |
| **V2a** | 2027-07 | Add Electrical (PEC 2017) and Meralco + Visayan Electric service applications. |
| **V2b** | 2027-09 | Add Solar / net metering (DOE, ERC). Shares the FEIS Solar kernel. |
| **V2c** | 2027-10 | Add HVAC load and ventilation. |
| **V3** | 2027-12 | Structural (NSCP 2015) and DHSUD subdivision. Multi-building federation review. |
| **V4** | 2028 | Export tier (US or Saudi) if FDG chooses to compete on Nova Flex's own ground. |

## 16. Founder decisions pending

The founder's call on each is needed before V0:

1. **Entity.** OPC, sole proprietorship, or small corporation? Impacts BIR, SEC/DTI filings and professional-review contract templates.
2. **First LGU and first PRC professional.** Southern Leyte (Maasin or Hinunangan), Cebu Metro, or Quezon City as the first LGU profile. First Sanitary Engineer / Master Plumber recruited for the review panel.
3. **Prices.** Confirm or adjust the PHP tiers: Free, Solo PHP 499, Studio PHP 2,499.
4. **Payments.** Confirm GCash and Maya first; delay Stripe/USD to V2 or earlier.
5. **Platform.** Confirm Android-first + PWA-reviewer; delay Windows to V2.
6. **Branding and domain.** Name and domain (not Nova Flex, not a near-mark on it). Avoid any imitation; FDG must look and read nothing like novaflex.tech. See R5.
7. **Review-panel model.** Fixed salary for reviewers, per-project fee, or revenue share.
8. **Open-source parts.** Which parts (if any) FDG open-sources — the calculator kernels could be, following the free-calculators pattern; the orchestration and the UI stay proprietary.
9. **Data residency.** Where cloud state lives — PH, SG, or US. RA 10173 permits transfers under the NPC's rules but a PH-first narrative is easier with PH residency.
10. **Timing of public announcement.** Private until V1a? Public landing page from V0? A noisy pre-launch can lose a defensible local-first position.

**On hold — founder decision, 2026-12-27.** The founder kept the freeze on new major software in [[../../11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-003_FDG_First_Payout_Commercial_Validation_Portfolio|FBIS-BP-003]] §1 and asked for the Master Plumber Reviewer app to be finished first. Building this agent does not start. The ten decisions above stay open.

## 17. Legal line — 2026-12-26

- **R1 (method and terms).** FDG's capture of novaflex.tech was within their explicit robots.txt and agent instructions; no Service use.
- **R3 (personal data).** No PH client data is in this blueprint, and no outside person is named.
- **R4 (copying).** No Nova Flex copy is reproduced. The agent pattern (project lead and discipline specialists, skills, rules, plugins, connections, bring-your-own AI, open file formats) is a common one.
- **R5 (public statements about third parties).** This blueprint says nothing about Nova Flex that is not already published on novaflex.tech. "What Nova Flex does not do" is framed as "the vendor does not disclose X on 2026-12-26", never as a defect.
- **R7 (payments and money handling).** FDG does not hold client money; plan payments go through an authorised merchant gateway. VAT and withholding follow Philippine tax law.
- **R8 (contract and terms).** Nova Flex's Terms treat its website as part of its Service and forbid reverse engineering its instructions, skills, calculators or models. FDG designs from Philippine codes and its own requirements and never builds from Nova Flex's code or content.
- **FDG internal.** This blueprint is Draft (founder-requested). It is not an authorization to spend or to begin coding. V0 cannot start until the founder answers §16 and the P0 installation gate is VERIFIED ([[../../03_Agentic Framework/FDG_PROJECT_START_SKILLS_SECURITY_GATE_2026-10-25|FDG-P0-SKILLS]]).

## 18. Related FDG records

- [[FEIS-CM-RSCH-0003 - Nova Flex Full-Stack Engineering Agent Public-Information Analysis and FDG Positioning 2026-12-26|FEIS-CM-RSCH-0003]] — the paired benchmark record.
- [[FEIS-CM-0902 - FDG Project Operations OS Complete Detailed Blueprint|FEIS-CM-0902]] — the wider platform this sub-OS plugs into.
- [[FEIS-CM-RSCH-0001 - Tixu Construction Manager Benchmark Extraction 2026-10-04|FEIS-CM-RSCH-0001]] — a construction-manager AI benchmark.
- [[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0009 - SurgePV Gap Analysis and FDG Solar Update Roadmap|FEIS-SOLAR-0009]] — the Southern Leyte and Eastern Visayas go-to-market ground we share.
- [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|FEIS-QTO-RSCH-0002]] and [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0003 - Bluebeam Revu Benchmark and Evidence Register|FEIS-QTO-RSCH-0003]] — drawing kernels that will feed the agent.
- [[../../11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-003_FDG_First_Payout_Commercial_Validation_Portfolio|FBIS-BP-003]] — first-payout commercial path.
- [[../../16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001]] — field evidence to clearance.

## 19. Corrections — 2026-12-26

Version 1.1 removes a wrong law citation, figures that had not been measured or checked, statements about Nova Flex that its pages do not support, and a wrong reference for the P0 gate. It also replaces unchecked wind and climate figures with "confirm" notes. The earlier text remains in git history.


## 20. Features to take from the public sample, and how FDG improves them (added 2026-12-26)

Source: [[FEIS-CM-RSCH-0003 - Nova Flex Full-Stack Engineering Agent Public-Information Analysis and FDG Positioning 2026-12-26|FEIS-CM-RSCH-0003]] §18. These are general engineering and software practices. FDG writes its own design, wording, symbols and formulas from Philippine codes and its own requirements, never from Nova Flex's pages, sheets or software. Proposed; not yet approved by the founder.

| Seen in the sample | FDG's Philippine version | When |
|---|---|---|
| A plan approved before work starts | Same, with a Filipino or Cebuano summary and approval on a phone | V1a |
| An assumption list while work carries on | Same list, but a safety-critical assumption blocks issue until the licensed reviewer confirms it | V1a |
| Design basis split into given, derived and assumed | Same, each with the code clause or the person that supplied it | V1a |
| Failed and skipped checks stated openly | Same; nothing is labelled for permit without a named PRC-licensed reviewer | V1a |
| Revision and check state on each file | Same, recording the reviewer's name, PRC number and date | V1a |
| Authority application as values to type | Fill the LGU's own form where it is published and its use is allowed; otherwise a value sheet with sources | V1a |
| A source and a limit on calculation lines | Same in metric, with Philippine code clauses checked against the current edition | V1a |
| Prepared-by and checked-by lines on every calculation page | Same, with the reviewer's PRC number and date filled only when they sign | V1a |
| A "moved in revision" column after a change | Same on every schedule and calculation that a change touches | V1b |
| Calculators that state what they leave out | Every FDG calculator states its limits and the code edition it follows | V1b |
| Whole-project backup | Same, plus offline capture and sync on Android | V1b |
| Free calculators | A few built from Philippine rules: water demand and tank size, water pipe size, septic tank size, drain and vent size | V1b |
| Clash check with BCF | After two or more disciplines exist | V2 |
| Free CAD library | Only if wanted: take from the original open libraries, check each licence at its source and give credit | Later |
| How-to posts | Filipino, Cebuano and English posts on permit and plumbing questions | From V1a |

## 21. Open-source parts to test before writing our own (added 2026-12-26)

Nova Flex's published third-party notices name the open-source programs and libraries its product ships ([[FEIS-CM-RSCH-0003 - Nova Flex Full-Stack Engineering Agent Public-Information Analysis and FDG Positioning 2026-12-26|FEIS-CM-RSCH-0003]] §8.1). FDG can take the same parts from their original sources under their own licences. Proposed; not yet approved by the founder. Nothing here has been installed, run or reviewed.

| Need | Candidates | Licence |
|---|---|---|
| Agent harness | OpenCode, compared with the harnesses FDG already uses | MIT |
| DXF and PDF sheets from a server | ezdxf, reportlab | MIT, BSD |
| DWG read and write | acadrust | MPL-2.0 |
| 2D drafting program for the reviewer | CADCraft | Apache-2.0 |
| IFC models, checks and clash | IfcOpenShell, IFC-Lite, BIMCraft | LGPL-3.0, MPL-2.0, Apache-2.0 |
| Steel, rebar and site design (later) | DetailCraft, CivilCraft | Apache-2.0 |
| Water supply and drainage analysis | WNTR, pandapipes, PySWMM | BSD family |
| Electrical network analysis (later) | pandapower | BSD |
| Drainage sizing code to study | openBIMstudio | MIT |

Before any of them goes into an FDG product:

1. Take it from its own repository, pin a version and keep its licence and notices.
2. Meet the licence duties. LGPL parts must stay replaceable with their source offered; changes to MPL files are shared; some names are trademarks a fork may not use.
3. Review its security and origin, more closely for projects only months old (all the "Craft" programs).
4. Check which code it follows. FDG's sizing must follow the Philippine codes in §4, whatever the library assumes.
5. Plan where it runs. These are desktop programs and server libraries, so the Android app (§6) would call them on a server, or work from cached results offline.

## 22. Open library ready for the first release (added 2026-12-27)

[[FEIS-DCKL-0002 - Open Reference Library Register and Licence Rules|FEIS-DCKL-0002]] now holds files that V1a can start from. They are drafts that no licensed professional has reviewed.

| Part of this plan | Ready as a draft | Still open |
|---|---|---|
| §4.3, areas 1 to 3 | Water, pump, drain, rain and septic formulas with check values ([[FEIS-DCKL-0003 - Engineering Formula Library\|FEIS-DCKL-0003]]) | Plumbing code tables, signed DOH AO 2019-0047, PAGASA rainfall |
| §7.1 roles | Shared rules and eight role files ([[FEIS-DCKL-0005 - AI Instruction and Skill Reference\|FEIS-DCKL-0005]]) | Tests on a live agent. Reading by a Filipino speaker |
| §7.3 hard rules | Written into the shared rules and 15 behaviour tests | The same tests inside the app |
| §12, sheets P-001 to P-501 | What each sheet must show, symbols, detail sheets, blank A1 and A3 ([[FEIS-DCKL-0004 - Drawing, CAD Part and Permit Sheet Reference\|FEIS-DCKL-0004]]) | One real, accepted set |
| §20 free CAD library | 259 CC0 parts | Philippine product sizes |
| §21 open-source parts | Sample models with answer keys to test them with | Nothing installed or chosen |

**Added to §4.1 and §4.2.** The first release also needs the Local Health Office and the sanitation rules, which version 1.3 left out. Use the 2021 rules, not the 1995 ones. Two of their points change a plumbing design: the first septic compartment is two-thirds of the tank, and a leaching field needs a soil test.
