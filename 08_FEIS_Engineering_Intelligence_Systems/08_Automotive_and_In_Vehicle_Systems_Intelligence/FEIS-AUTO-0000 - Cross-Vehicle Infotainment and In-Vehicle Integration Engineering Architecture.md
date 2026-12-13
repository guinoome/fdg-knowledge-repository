---
document_id: FEIS-AUTO-0000
title: Cross-Vehicle Infotainment and In-Vehicle Integration Engineering Architecture
created: 2026-12-12
status: PROPOSED / EVIDENCE-GATED / NO_VEHICLE_ACCESS_AUTHORIZED
owner_domain: FEIS Automotive and In-Vehicle Systems Intelligence
related: FEIS-AUTO-INDEX-0000; FPJIS-FUTURE-0002; FPJIS-FUTURE-0004; FPJIS-FUTURE-0005; FPJIS-FUTURE-0006; FEIS-MECH-ECU-0001
---

# FEIS-AUTO-0000 — Cross-Vehicle Infotainment and In-Vehicle Integration Engineering Architecture

> [[FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS]] → [[08_FEIS_Engineering_Intelligence_Systems/08_Automotive_and_In_Vehicle_Systems_Intelligence/00_Automotive_and_In_Vehicle_Systems_Intelligence_Master_Index|Automotive & In-Vehicle Systems Intelligence]] → this document.

## 1. Purpose

Establish a reusable engineering architecture for future FDG infotainment updates and in-vehicle digital experiences across vehicle manufacturers, models, model years, markets and head-unit platforms.

The architecture must support aftermarket Android head units, OEM-authorized applications and SDKs, Android Automotive OS (AAOS), phone-projected Android Auto and Apple CarPlay, manufacturer-specific systems and authorized external display interfaces. These environments are not interchangeable. No universal app, installer, firmware assumption or API is presumed.

**Design objective:** one FDG-owned, provider-neutral product architecture, replaceable platform adapters and a versioned vehicle compatibility registry.

## 2. REUSE / EXTEND decisions

| Existing FDG asset | Decision | Boundary |
|---|---|---|
| FPJIS-FUTURE-0002 RPM-Synchronized Vehicle Sound | REUSE | Separate audio/DSP concept; may consume authorized read-only signals |
| FPJIS-FUTURE-0004 Automotive Thin Client and Wi-Fi Content Delivery | EXTEND | Keep the small offline runtime and selected content packs; add platform capability manifests and update gates |
| FPJIS-FUTURE-0005 2023 Hilux Factory Infotainment Feasibility | EXTEND | Retain as a vehicle-specific case; only verified Hilux evidence may be used for that configuration |
| FPJIS-FUTURE-0006 Sharkware BYD Shark 6 Benchmark | REUSE AS BENCHMARK | Learn from modular product structure, model gating, setup and local-first operation; do not copy vendor IP/code |
| FEIS-MECH-ECU-0001 motorcycle ECU plan | REUSE THE BOUNDARY | Reuse no-write and provenance principles; motorcycle protocol assumptions do not transfer to cars |

No existing automotive project is replaced.

## 3. Separate vehicle domains

1. **Centre infotainment:** home, permitted apps, media, navigation and non-safety personalization.
2. **Driver instrument cluster:** speed, warning lamps and required vehicle information. This is a separate, higher-criticality interface.
3. **Camera and parking display:** reverse camera, 360-degree view, parking sensors and factory camera switching.
4. **Audio:** radio, media, navigation, calls, warnings and optional FDG sound.
5. **Vehicle data:** only the smallest authorized set of read-only measurements needed by an approved feature.
6. **Accessories and controls:** supported Bluetooth controls, USB storage and steering inputs.
7. **Distribution and maintenance:** installation, licensing, update, compatibility, recovery and support.

FDG must not replace, mask, delay, suppress, falsify or downgrade factory safety alerts, warning indicators, reverse-camera views, parking displays, ADAS alerts, AVAS, emergency chimes or required driver information. Non-safety UI/audio must yield to OEM safety behavior. If this cannot be guaranteed, the integration is blocked.

## 4. Integration tiers

| Tier | Environment | Potential capability | Evidence gate |
|---:|---|---|---|
| 0 | Desktop/simulator/bench | UI, content, synthetic signals and workflow | Repeatable simulator and test fixtures |
| 1 | Android Auto / CarPlay | Only permitted app categories and surfaces | Exact projection mode, current policy, OEM support and UI tests |
| 2 | AAOS / OEM app distribution | Apps and vehicle properties exposed to the installed app | Exact OS release, permissions, OEM APIs and approved distribution |
| 3 | Aftermarket Android head unit | App-owned UI/data and supported installer/ADB | Exact hardware/build, owner authorization and tested recovery |
| 4 | OEM SDK / manufacturer-authorized interface | Published native or approved extension | OEM documentation, written permission, supported vehicle list and validation |
| 5 | Closed proprietary OEM system | Passive feasibility or separately authorized external/companion route | Published evidence of an allowed access channel |

A CarPlay-compatible Android box runs its own experience through an allowed input/session. It does not thereby replace the OEM Home screen, rewrite native menus or gain driver-cluster access.

## 5. Vehicle compatibility registry

Every capability claim is bound to an exact configuration. Required fields:

- manufacturer, model, model year, market, trim and variant code;
- head-unit supplier, model/part number, hardware revision and display geometry;
- platform family, OS/build, OEM firmware, security patch and app distribution method;
- projection modes, published OEM APIs, permitted vehicle properties and required permissions;
- camera, cluster, audio, Bluetooth, USB and steering-control capabilities;
- tested app/adapter versions, evidence sources, date, limitations and OTA regression status.

Allowed compatibility states: UNKNOWN, RESEARCHED, SIMULATOR_ONLY, BENCH_VERIFIED, VEHICLE_VERIFIED, OEM_APPROVED, BLOCKED and REGRESSION.

UNKNOWN is valid. Do not infer compatibility from vehicle year, brand, trim, another market, a different head-unit supplier or screenshots.

## 6. Modular FDG application architecture

- **Core Runtime:** lifecycle, navigation, settings, themes, localization, diagnostics, offline mode and recovery.
- **Compatibility Manager:** vehicle profile, verified capabilities, firmware bounds, permission and feature gates.
- **Home/Dashboard:** user-owned cards, shortcuts, supported non-safety widgets and layouts.
- **Instrumentation:** verified measurements only; native cluster integration has a separate OEM authorization gate.
- **Camera:** supported feeds/recording only where APIs, privacy and OEM camera priority are established.
- **Audio:** permitted media and optional sound with OEM/OS focus and warning priorities.
- **Physical Controls Adapter:** supported Bluetooth/USB/steering inputs mapped to approved app actions only.
- **Content Manager:** signed manifests, selected downloads, storage, entitlement and rollback.
- **Installer/Recovery:** platform preflight, authorization, package integrity, data-preserving updates and safe restoration.
- **Optional modules:** parked/camping tools, off-road visualization, energy display, ambient lighting and performance displays only where verified.

No module may silently gain extra privileges during an update. Optional graphics require measured CPU, GPU, RAM, thermal and storage budgets.

## 7. Vehicle data interface — read-only by default

Prefer, in order: (1) published manufacturer-authorized APIs; (2) officially supported AAOS vehicle properties available to the app; (3) separately authorized read-only diagnostics/OBD interfaces with a vehicle-specific allowlist; (4) simulator or clearly labelled estimate when no trusted live signal exists.

Each signal record must include signal ID, vehicle profile ID, value, unit, source type, source identifier, timestamp, monotonic receive time, quality state, permission basis and conversion version. Quality states include VALID, STALE, OUT_OF_RANGE, UNAVAILABLE, ESTIMATED and SIMULATED.

Do not infer EV motor RPM from vehicle speed or report an estimate as a sensor reading.

**No-write boundary:** no ECU/TCU/BMS/inverter/ADAS/braking/steering/airbag/charging/actuator commands; no arbitrary CAN transmit; no calibration, coding, diagnostic clearing, programming, firmware flashing, bootloader unlock, privilege escalation or OEM signature bypass. An authorized OBD live-data read is distinct from a controller write. Restrict read requests to a model-verified allowlist and rate limit.

Expose narrow read-only interfaces. Do not expose vehicle setters, raw bus transmit, DTC clear, actuation or flashing methods. If the software/dependency/hardware path cannot enforce the boundary, do not connect to the vehicle.

Validate units, ranges, freshness, permission and source. On stale, missing, contradictory or implausible data, mark unavailable or disable/mute dependent functionality. Never present an old value as current.

## 8. UX, driver distraction and OEM priority

Complex configuration, downloads, payment, installation, video, browsing and extended diagnostics are parked-only or managed from phone/desktop outside driving, subject to law and platform policy. In-motion experiences must be glanceable and approved for the target platform.

Required UX: obvious path to OEM Home/stock interface; immediate exit/disable/mute; clear live versus simulated/estimated labels; factory camera and warning priority; and restoration limited to reversible FDG-owned state. Do not claim OEM firmware restoration or warranty protection.

## 9. Local-first content, updates and recovery

Extend FPJIS-FUTURE-0004. Normal driving must not depend on network availability.

- Keep the core runtime small and usable offline for approved features.
- Download selected content over secure Internet or trusted local Wi-Fi while parked/authorized.
- Use signed, versioned, data-only packs with platform compatibility, runtime minimum, hashes, provenance, size and resource budgets. Do not load arbitrary executable scripts/native plugins from theme packs.
- Stage, verify signature/hash, compatibility, entitlement and storage, then atomically activate. Failed updates retain the prior working version.
- Record source firmware, app/adapter version, package hash, update action and result.
- Before vehicle OTA, surface compatibility and obtain current evidence/support. Manufacturer OTA may break an integration.
- Preserve user data, rollback and recovery. Restore FDG-owned settings only; do not promise firmware reversal, dealer invisibility or warranty preservation.

## 10. Camera, cluster and audio gates

**Camera:** establish exact source/API, count, permissions, format, frame rate, encode/decode load, storage endurance, privacy and switching behavior. Factory reverse/parking view overrides FDG layers. Parked surveillance needs consent, privacy, battery and legal review.

**Driver cluster:** only OEM-published, explicitly authorized extension points qualify. Centre-screen access, phone projection, emulator or generic Android head unit does not establish native cluster access. Preserve required speed/warning/status display and test failure/recovery separately.

**Audio:** map OEM/OS focus, media/phone/navigation/warning priority, route changes, wired/Bluetooth latency, volume caps and fail-safe mute. Never bypass mandatory chimes, ADAS/AVAS or OS audio focus. FPJIS-FUTURE-0002 retains sound-synthesis ownership.

## 11. Cybersecurity, privacy and supply chain

Require owner consent and least privilege. Do not collect contacts, call content, location history, cabin video, microphone or unnecessary safety data for unrelated features. Keep telemetry local by default; no VIN, raw signal or footage upload without a separately authorized purpose.

Before release: verify package origin/signature/hash, dependency inventory/SBOM and provenance; justify permissions; secure pairing and local services; avoid default credentials and unauthenticated control sockets; separate licence, entitlement, payment and device identity; harden offline cache/update rollback; complete threat modeling and FAIS review; implement retention/deletion and incident response.

Do not copy Sharkware's named service providers merely because its public policy mentions them. Select FDG providers through security, privacy, cost and replaceability review.

## 12. Verification lifecycle and release states

| Stage | Evidence | State |
|---|---|---|
| Desktop/simulator | Synthetic signals, UI/state tests, accessibility | SIMULATOR_ONLY |
| Platform/API review | Official docs, permission and policy eligibility | RESEARCHED |
| Bench head unit | Exact hardware/OS/firmware, install, resources, permissions and recovery | BENCH_VERIFIED |
| Parked vehicle | Owner authorization, no-write verification, OEM baseline, camera/audio/controls/restore tests | VEHICLE_VERIFIED for tested configuration only |
| OEM approval | Written approval and distribution/validation evidence | OEM_APPROVED within stated scope |
| OTA regression | Repeat affected acceptance tests after firmware/app change | Retain state only if evidence passes |

Minimum negative tests: wrong model/firmware, missing API, denied/revoked permission, stale/out-of-range signal, Wi-Fi drop, interrupted install, bad signature/hash, low storage/battery, restart, crash, audio-focus conflict, camera/reverse override, control mismatch, OTA regression, data preservation and rollback. Safety-priority failure blocks release.

## 13. Required project artifacts

Every real vehicle integration produces: vehicle/head-unit identity report; capability manifest; supported-feature matrix; requirement/evidence traceability; explicit unknowns; API/camera/audio/input/data/storage contracts; read-only/no-write verification; parked/in-motion UX map; update/migration/rollback plan; test evidence; privacy/security/licensing/regulatory/warranty review; and owner/OEM decision record.

Research, simulator, bench, vehicle validation, OEM approval, user acceptance and payment are distinct states. None is inferred from another.

## 14. Execution sequence and authority

REUSE → DISCOVER → CHALLENGE → SCOPE → PROTOTYPE → TEST → AUTHORIZE → VERIFY → RELEASE → LEARN.

Start with existing FDG references and the Sharkware benchmark. Identify exact target vehicle/head-unit variants and published APIs. Compare AAOS, phone projection, OEM SDK, aftermarket Android and external-interface routes. Select one vehicle and one non-safety slice. Prototype in simulator with synthetic signals. Obtain required owner/OEM/legal approvals before physical integration. Bench, then parked-vehicle test. Independently verify the no-write boundary. Release only tested vehicle/firmware/app combinations.

This is a proposed reusable architecture, not a build-ready vehicle integration package. It authorizes no installation, live telemetry, head-unit modification, ECU/CAN write, firmware change, purchase, customer rollout or production deployment. Each actual vehicle project requires a bounded FPJIS work package and model-specific evidence.