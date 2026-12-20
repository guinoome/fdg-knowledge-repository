---
document_id: FPJIS-FUTURE-0006
title: Sharkware BYD Shark 6 Infotainment Benchmark and Public-Site Reverse Engineering Dossier
created: 2026-12-12
status: PUBLIC_REFERENCE_RESEARCH / BENCHMARK_ONLY / NO_VEHICLE_ACCESS_OR_BUILD_AUTHORIZED
owner_domain: FPJIS Reference Library
target: Sharkware, sharkwarehub.com, third-party software/hardware for BYD Shark 6
research_scope: Public pages, public frontend assets, public policies and public installation information
related: FEIS-AUTO-0000; FPJIS-FUTURE-0002; FPJIS-FUTURE-0004; FPJIS-FUTURE-0005
---

# FPJIS-FUTURE-0006 — Sharkware BYD Shark 6 Infotainment Benchmark

> [[FDG Ecosystem]] → [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/README|FPJIS Reference Library]] → this benchmark. Cross-vehicle architecture: [[08_FEIS_Engineering_Intelligence_Systems/08_Automotive_and_In_Vehicle_Systems_Intelligence/FEIS-AUTO-0000 - Cross-Vehicle Infotainment and In-Vehicle Integration Engineering Architecture|FEIS-AUTO-0000]].

## 1. Purpose and decision

Capture Sharkware's publicly observable product ecosystem as a reference for future FDG infotainment, display, vehicle-interface and connected-vehicle projects across multiple manufacturers.

**Decision: REUSE its design lessons; EXTEND existing FDG automotive architecture; do not copy proprietary code, brand, artwork, binaries or protected mechanisms.** This is a benchmark, not a requirement set, final design, technical compatibility certification or build authorization.

FDG's objective is a reusable, vehicle-agnostic capability. Each integration still requires its own make/model/year/market/trim/head-unit/firmware evidence. No universal app, API or installer is assumed.

## 2. Research method and boundary

Research date: 12 December 2026. The public domain map and crawl returned 15 pages. Inspected homepage, software/hardware catalogues, product pages, Performance compatibility, screenshots, checkout display, public download/recovery, installation guide, terms, privacy and public frontend assets.

Evidence labels: PUBLIC_SITE_FACT, VENDOR_CLAIM, PLANNED_VENDOR_FEATURE, FDG_INFERENCE and UNKNOWN.

No customer login, licence key, protected installer download, authenticated endpoint, private API, vehicle connection, head-unit shell, firmware or ECU/CAN traffic was accessed. No access control was bypassed. Public source visibility does not grant code or asset reuse rights.

## 3. Public product catalogue

Prices are an AUD snapshot observed 12 December 2026. Public pricebook version: au-retail-final-2026-12-11. Prices are not a live quotation.

| Product | Public price | Published purpose/status |
|---|---:|---|
| Sharkware / Shark Hub | A$54.99 | Home dashboard, shortcuts, vehicle controls, gauges, range/off-road view |
| SharkSight | A$79.99 | Factory-camera views, loop recording, protected clips and export |
| Camp Mode | A$44.99 | Parked/camping setup, levelling, battery and cabin settings |
| Cluster Pro | A$164.99 | Driver-display layouts and gauges |
| ADB Rescue | A$20.99 | Authorized installation/recovery helper |
| SharkGuard | A$20.99 in pricebook; page says coming soon | App discovery and permission review |
| Shark Transfer+ | A$24.99 | Transfer of user-selected Android APKs from Mac/Windows |
| God Mode / Driver Assist | A$20.00 in-app | Supported startup/driver preferences |
| Android Phone Installer | Free | Beta phone-based setup; Android 11+ stated |
| Shark 6 Performance Test | Free | Email-verified Performance compatibility test |
| Waze for Shark | Free owner download | Waze on centre display for eligible owners |
| SharkTrigger | A$420.99 | Ten physical switches and two rotary knobs; Premium required |
| Modified USB Module | A$215.99 | Recording storage and backup wired setup/recovery |
| Ambient Light | A$149.99 | Cabin lighting controls using supplied stock app |

### Product capability and release-state summary

- **Sharkware/Hub:** configurable home cards, shortcuts, gauges, range, off-road pitch/roll, supported seat comfort memory, temperature synchronization, driver preferences, Pet Mode, trailer/tow information, Extended Fuel calculations, themes, wallpaper, lighting and Trigger integration. Up to 200 gauges, custom layouts and a dedicated Energy/power-flow view are labelled as next-OTA features.
- **SharkSight:** current-release claims include one/two recording views, loop recording, clip protection and export. Four-camera views/recording, parked Sentry, human detection, motion alerts, safe-location suppression and 12 V/high-voltage safeguards are described as upcoming.
- **Camp Mode:** parked precondition checks, selectable supported cabin/display settings, restoration of supported settings it changes, roof-tent levelling from pitch/roll, SOC alert threshold and parked driver display. Vendor states it leaves SharkSight recording settings alone and works independently of Cluster Pro.
- **Cluster Pro:** 100 gauge faces and 20 dial styles stated; selected readings independently of gauge face and save layouts. Movable map/camera overlays and indicator-triggered side views are planned for a future OTA.
- **ADB Rescue / Transfer+:** guided authorized setup/recovery and user-selected Android APK transfer. Actual internal mechanisms are unknown.
- **SharkGuard:** app discovery, review of 100+ permissions, local baseline comparison and opening Android settings. Pricebook and page availability status are inconsistent.
- **Phone Installer:** supported setup from an Android 11+ phone on the same Wi-Fi/hotspot; beta status, phone live-view roadmap.
- **SharkTrigger:** ten switches, two rotary knobs, direct Bluetooth pairing claim, switch up/down actions, knob rotation/press/long-press actions and colour/brightness controls. Bluetooth chipset, GATT, security, latency, range and recovery are unknown.
- **USB Module / Ambient Light:** compatible recording storage, clip export and backup wired setup/recovery are claimed. Hardware electrical characteristics, controller protocol, storage limits and endurance are unknown.

## 4. Vehicle compatibility

The storefront explicitly distinguishes BYD Shark 6 Premium and Performance.

| Product/capability | Premium | Performance |
|---|---|---|
| Sharkware Hub, SharkSight, Camp Mode, Cluster Pro | Listed | Marked unavailable |
| ADB Rescue, Transfer+, Waze | Listed/owner pathway | Marked unavailable |
| SharkTrigger | Premium required | Marked unavailable |
| Modified USB Module | Listed | Listed; included independent app stated |
| Ambient Light | Listed | Listed |
| Android Phone Installer | Free tool | Free tool |
| Performance Test | Not the Performance pathway | Free email-verified test; ADB must be unlocked before installation |

Engineering lesson: model name alone is insufficient. Feature gates must identify exact vehicle, head-unit hardware and software revision.

## 5. Public pricing bundles

| Bundle | Price |
|---|---:|
| Sharkware + SharkSight | A$114.99 |
| Sharkware + Camp Mode | A$89.99 |
| SharkSight + Camp Mode | A$115.99 |
| Sharkware + SharkSight + Camp Mode | A$150.99 |
| Cluster Pro + SharkSight | A$219.99 |
| SharkTrigger + Sharkware | A$439.99 |

The selector requests model/destination and supports owner-price lookup. Checkout separates previous licences, vehicle variant, billing country, product selection and compatibility acknowledgements. A public estimate is not an authenticated quote, payable amount or payment confirmation.

FDG lesson: use compatibility-aware package selection, dependencies, itemized price, destination and explicit acknowledgements. Separate estimate, verified quote, payment, entitlement and installed state.

## 6. Installation and recovery observations

The public guide instructs owners to enable ADB and check the head-unit banner says “Turn on ADB debugging!”. It provides Mac and Windows guides for Sharkware, SharkSight, Cluster Pro and Camp Mode, and describes connecting computer and vehicle on the same Wi-Fi/network or via supported USB.

The public recovery page requests product, purchase email, licence key and operating system before verification. It advises extracting the archive and preserving existing app/data during updates. It warns that a bound Windows installer can reject supported vehicles and states Windows execution is awaiting VM verification. This is a public vendor warning, not an FDG-reproduced defect.

FDG lesson: installer preflight, authorization, file integrity, connection state, data-preserving updates, recovery and clear distinction between connection-ready and install-complete are essential.

## 7. Public website/frontend architecture

Publicly served assets referenced by the homepage:

- route-policy.js — client-side route/parameter allowlist.
- storefront/content.js — product copy, features, media/gallery metadata and release notes.
- shop.mjs — page rendering and navigation.
- selector.mjs — product selection, compatibility display and checkout routing.
- approved-retail-projection.mjs — public versioned pricebook and bundles.
- customer.mjs and policies.mjs — help and policy content.
- existing-review-dialog.js — review submission flow.
- shop.css, selector.css and customer.css — presentation.

The pricebook identifies version au-retail-final-2026-12-11. Package selection uses browser sessionStorage. Public browser pricing is not proof of authenticated customer pricing. Review submission publicly references a Supabase Edge Function; no review/customer records were queried.

FDG inference: separating product content, catalogue, selection/pricing, routing and customer-help responsibilities is a useful modularity pattern. Reuse the lesson, not the code.

## 8. Privacy, security, warranty and OTA disclosures

Published policy says Stripe processes payment data and payment data is not stored directly by Sharkware. The site names Supabase for selected storage/review/notification functions, Resend for notifications and a short-lived hashed network identifier for abuse control. Phone-app privacy material describes licence checks, local Wi-Fi/hotspot communication, optional QR scanning/Bluetooth and saved clips. These are vendor disclosures, not independently audited system behavior.

Terms describe Sharkware as independent third-party software, not affiliated with or endorsed by BYD. They acknowledge that BYD/dealer/head-unit software changes may restrict functionality and recommend contacting support before OTA updates. Future compatibility is not guaranteed.

FDG must define its own privacy, consent, licensing, retention, payment and software-supply-chain controls. Do not adopt vendor choices simply because they appear in a competitor policy.

## 9. Crawl discrepancies and asset rights

The domain map exposed product, catalogue, help, download, compatibility and policy routes. Some mapped legacy routes returned 404 during direct retrieval; some update routes returned generic download content. This is a crawl-time observation, not proof a route is permanently removed.

Screenshots mix live-looking UI, emulator previews, product illustrations, demo readings and planned features. SharkSight media credits PandaSet by Hesai and Scale AI under CC BY 4.0, with stated edits. That does not grant FDG reuse permission; verify asset rights before reuse.

## 10. Unknowns — not established by public research

- Exact head-unit SoC, CPU/GPU, RAM, storage, Android build, OEM modifications, boot chain and security patch.
- Application package IDs, binaries, signatures, permissions, services, native libraries, APIs and source code.
- Vehicle signal source, scaling, units, sampling rate, timestamps, freshness, failure behavior and calibration.
- Camera topology, stream format, frame rate, codecs, recording internals and storage behavior.
- Cluster communication/API, permissions, indicator-event path and OEM authorization.
- Trigger Bluetooth chipset/profile/packets/security/firmware/range/reconnection.
- USB electrical design, controller, VID/PID, storage/filesystem support, power and endurance.
- Installer binary signature, SBOM, provenance, malware assessment and physical-device results.
- Measured performance, thermal behavior, latency, battery consumption and OTA regression.

Do not infer these from marketing, screenshots or product descriptions.

## 11. REUSE / EXTEND / MERGE / REPLACE / NEW disposition

| Decision | FDG asset | Result |
|---|---|---|
| REUSE | FPJIS-FUTURE-0002 | Retain as separate audio/DSP concept with read-only signals and audio safety |
| EXTEND | FPJIS-FUTURE-0004 | Add platform capability manifests, signed data-only packs, rollback and compatibility gates |
| EXTEND | FPJIS-FUTURE-0005 | Keep Hilux as one vehicle-specific case, not a generic compatibility claim |
| REUSE AS BENCHMARK | Sharkware | Capture modular product structure, platform gating, setup and packaging |
| EXTEND | FEIS Automotive branch | Add cross-vehicle taxonomy, interface contracts and verification |
| MERGE | Automotive knowledge navigation | Link sound, marketplace, thin client, Hilux and Sharkware references under FEIS architecture |
| REPLACE | None | No approved FDG architecture is displaced |
| NEW | FPJIS-FUTURE-0006 | Dated public benchmark and evidence register |

## 12. Next work packages

1. Define a vehicle/head-unit capability record covering make/model/year/market/trim, supplier/part number, OS/firmware, screen/cluster topology, official APIs, camera/audio/USB/Bluetooth interfaces, permissions and OTA history.
2. Select one owner-authorized target vehicle and perform passive identification first.
3. Select one integration tier from simulator, published SDK, AAOS permissioned API or manufacturer-authorized interface.
4. Prototype a small offline-first infotainment shell with synthetic values and signed data-only content.
5. Define read-only telemetry, display, camera, audio, input, content-pack and recovery contracts.
6. Complete hazard analysis, privacy/security review and FAIS evidence-first validation before real-vehicle integration.

**No installation, live telemetry, vehicle bus access, head-unit rooting, OEM firmware modification, ECU/CAN write, external purchase, customer deployment or compatibility claim is authorized by this benchmark.**

## 13. Public source register

- https://www.sharkwarehub.com/
- https://www.sharkwarehub.com/software
- https://www.sharkwarehub.com/hardware
- https://www.sharkwarehub.com/performance
- https://www.sharkwarehub.com/products/sight
- https://www.sharkwarehub.com/products/god
- https://www.sharkwarehub.com/products/guard
- https://www.sharkwarehub.com/products/waze
- https://www.sharkwarehub.com/products/phone
- https://www.sharkwarehub.com/checkout?item=hub
- https://www.sharkwarehub.com/qa-order-download.html
- https://sharkware-install.vercel.app/
- https://www.sharkwarehub.com/Sharkware-Windows-Connection-and-Installation-Guide.pdf
- https://www.sharkwarehub.com/Sharkware-Mac-Connection-and-Installation-Guide.pdf
- https://www.sharkwarehub.com/screenshots.html
- https://www.sharkwarehub.com/terms.html
- https://www.sharkwarehub.com/privacy.html

---

Evidence boundary: public-site research only. Every future vehicle project requires exact-device evidence; this report does not establish interoperability.

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- Fetch only public pages that the manufacturer's own sites link to, after checking their terms. Do not probe unlinked, QA or download routes (R1, R8).
