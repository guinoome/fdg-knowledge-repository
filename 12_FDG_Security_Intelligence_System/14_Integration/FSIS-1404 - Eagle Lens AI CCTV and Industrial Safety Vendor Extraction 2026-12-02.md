---
document_id: FSIS-1404
title: Eagle Lens — AI CCTV Monitoring and Industrial Safety Vendor Extraction
status: EXTRACTED_VENDOR_CLAIMS / REFERENCE_ONLY — not an FDG dependency, not a procurement or deployment approval
owner: FSIS
related_systems: FBPOIS, FMIS, FWIS, FEIS, Nex
extends: FSIS-1403
source: https://theeaglelens.com/ (public site, read without login; no form submitted, no contact made)
source_read_date: 2026-12-02
---

# FSIS-1404 — Eagle Lens Vendor Extraction

**Disposition: REFERENCE.** Extends [[12_FDG_Security_Intelligence_System/14_Integration/FSIS-1403 - AI CCTV Camera Integration and Local Surveillance Architecture|FSIS-1403 AI CCTV architecture]] with a commercial-vendor view. FSIS-1403 remains the FDG architecture direction (vendor-neutral, local-first, evidence-preserving). Everything below is a **VENDOR CLAIM — NOT VERIFIED** unless tagged FACT (observed in the fetched files). No product, demo, model, certification or customer evidence was seen.

## 1. What was actually retrievable

- The site is a **small static, client-rendered page set**: `index.html` shell + one `app.js` (≈12 KB) that builds all copy in the browser, `style.css`, Font Awesome from cdnjs. FACT.
- Live pages: Home, Solutions, About Us, Our Company, Contact (`*.html`). FACT (HTTP 200).
- The `sitemap.xml` (generated 2025-08-09) still lists `/blogs`, `/schedule-demo`, `/eagle-lens-demo`, `/terms`, `/legal`, `/privacy` and three blog posts. **All of these returned 404 on 2026-12-02.** FACT. The site was apparently rebuilt after that sitemap; the old content is gone from the live host. `robots.txt` is also 404.
- Three archived blog slugs indicate earlier offerings: *precision ANPR camera solution*, *AI-powered surveillance you can trust*, *AI-powered vision for safer, smarter, more efficient operations*. INFERENCE from titles only — article text was not retrievable. Prior content may exist in a web archive (not checked).
- A reference to `logo.jpg` in the header does not match the served `logo.jpeg` asset. FACT (minor quality signal, unmaintained-site indicator).

## 2. Company and positioning (VENDOR CLAIM)

| Item | Extracted |
|---|---|
| Name / tagline | Eagle Lens — "AI-powered computer vision, CCTV monitoring and industrial safety solutions"; "See more. Know sooner. Act smarter." |
| Pitch | Turn everyday/existing camera footage into intelligence for safer workplaces and smarter operations |
| Footprint | "United Kingdom · Pakistan"; one UK-format business phone/WhatsApp number on the site. Operator legal entity, registration, address, team and customers: **UNKNOWN** — none published. |
| Social channels | Instagram, X, YouTube, TikTok, Threads, Facebook, LinkedIn (company page) |
| Headline metrics | "24/7 monitoring potential", "AI + CCTV built around existing systems", "Custom solutions" — **no quantitative performance, accuracy, uptime or customer figures** |
| Copyright | © 2025 |

## 3. Offering map (six solution lines)

1. **AI CCTV Monitoring** — turn existing camera feeds into actionable visual insight.
2. **Drone Safety Monitoring** — inspect complex sites with aerial visual intelligence.
3. **Safety Dashboard & Analytics** — events, alerts and trends in one place.
4. **Industrial Safety Detection** — hazards and PPE compliance issues.
5. **IoT & Worker Monitoring** — connect site intelligence with safety workflows.
6. **Custom Computer Vision** — purpose-built detection models per operation.

Each is described generically with the same three bullets: custom detection/workflow configuration, visual event review with actionable alerts, integration planning and ongoing improvement. No model names, supported hardware, protocols (RTSP/ONVIF), edge-vs-cloud, retention, latency, false-alarm rates or integrations are stated.

**Delivery method (4 steps):** Understand → Connect (assess existing camera feeds and integration needs) → Detect (configure detection workflows and alerts) → Improve (feedback and optimisation). FAQ: integration "depends on camera hardware, available video streams and network setup"; compatibility assessed before deployment; custom models possible "depending on data conditions".

**Sales motion (FACT):** contact form builds a message and opens **WhatsApp** to the vendor number; states "No data is stored by this website." No demo booking, pricing, trial or self-service in the current site.

## 4. Gaps that matter for a security and monitoring buyer (what the vendor does NOT show)

Use this as the diligence checklist when comparing any AI-CCTV vendor, Eagle Lens included:

- Privacy/terms/legal pages (listed in the old sitemap, now 404) — no data-protection basis, retention, DPA, or lawful-use statement is visible. For UK/EU-style regimes this is a legal gate (see FLIS-0602 below).
- Where video is processed and stored (local, edge, cloud, which region/provider), who can view feeds, access control, audit log, encryption.
- Worker-monitoring ("IoT & Worker Monitoring", PPE detection) implies **processing of employees' images**; no consent, notice, works-council or proportionality guidance is shown.
- ANPR (per old blog titles) implies vehicle/number-plate personal data processing; no regime statement.
- Any certifications (ISO 27001, SOC 2), pen-test, vulnerability disclosure, SLA, support hours, model accuracy evidence.
- Customer references and deployments: none.

## 5. Implications for FDG (proposals for owner review — nothing approved)

| Target | Observation | Proposed action |
|---|---|---|
| **FSIS-1403 pilot** | Eagle Lens markets a *services-led, bring-your-own-camera* model, the same problem FSIS-1403 solves with go2rtc/Frigate/Clearcam. | Keep FSIS-1403's open, local-first pilot as the baseline. Treat Eagle Lens only as a market reference for packaging (assess → connect → detect → improve) and for use-case naming (PPE, hazard detection, drone inspection, ANPR). |
| **FBPOIS / FMIS / FWIS** | Industrial safety detection and "alerts → safety workflows" overlap FDG's concern-to-clearance flow. | Candidate pattern only: a detection event becomes a *Concern* with attached evidence in the existing Evidence-to-Clearance workflow ([[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001]]); human review required before any operational clearance or disciplinary use. No new interface. |
| **Privacy / legal** | Worker and number-plate monitoring are the high-risk parts of this category. | Before any FDG offering involving people or plates, assess against [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] and the FSIS-1403 §8 privacy/evidence controls; missing evidence = release blocked. |
| **FBIS / selling** | Competitor claims are unquantified. | FDG claims, if any, must be test-backed and approved under the [[11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-002_FDG_Social_Platform_Launch_Content_Engine_Blueprint|FBIS claim gate]]; do not copy "24/7" style promises without measurement. |
| **Positioning** | A thin, unverified vendor site is a weak competitor signal, not evidence of market maturity. | INFERENCE. A wider scan (Hikvision/Axis/Frigate-based integrators, local PH/UK installers) is needed before any competitive conclusion. |

## 6. Not done and next smallest step

- Not done: no contact with the vendor, no form submission, no demo request, no social-channel review, no web-archive retrieval of the old blog/terms/privacy pages, no trademark or company-registry lookup.
- Next smallest valuable step: retrieve the archived (Aug 2025) blog and legal pages from a public web archive if the founder allows that host, then record what ANPR/surveillance claims and data-handling terms the vendor previously made. Host must be added to the environment allowlist first.

## Links

- [[12_FDG_Security_Intelligence_System/14_Integration/FSIS-1403 - AI CCTV Camera Integration and Local Surveillance Architecture|FSIS-1403 AI CCTV Camera Integration]]
- [[12_FDG_Security_Intelligence_System/14_Integration/FSIS-1400 - FDG Security Integration Master Index|FSIS-1400 Security Integration Master Index]]
- [[12_FDG_Security_Intelligence_System/10_Security_Intelligence/FSIS-1001 - Security Risk Intelligence|FSIS-1001 Security Risk Intelligence]]
- [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804 Client Data Security Gate]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001 Evidence-to-Clearance]]
- [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602 Digital Product Legal Gate]]
- [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA study (sibling competitor reference)]]
