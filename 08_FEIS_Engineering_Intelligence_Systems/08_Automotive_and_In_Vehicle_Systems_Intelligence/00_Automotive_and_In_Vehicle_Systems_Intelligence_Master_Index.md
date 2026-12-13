---
document_id: FEIS-AUTO-INDEX-0000
title: Automotive and In-Vehicle Systems Intelligence Master Index
created: 2026-12-12
status: PROPOSED_ENGINEERING_CAPABILITY_BRANCH
owner_domain: FEIS
---

# Automotive and In-Vehicle Systems Intelligence Master Index

> [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS Master Index]] → this document.

## Purpose

A reusable, vehicle-agnostic knowledge branch for infotainment, in-vehicle displays, authorized interfaces, connectivity, software updates, recovery and evidence-based compatibility across vehicle manufacturers.

FEIS owns engineering meaning and verification. FPJIS owns project scope, requirements, work packages and acceptance. FLIS, FSIS, FAIS and FMCIS retain their existing legal, security, audit and collaborator authorities.

## Canonical architecture

- [[08_FEIS_Engineering_Intelligence_Systems/08_Automotive_and_In_Vehicle_Systems_Intelligence/FEIS-AUTO-0000 - Cross-Vehicle Infotainment and In-Vehicle Integration Engineering Architecture|FEIS-AUTO-0000 — Cross-Vehicle Infotainment and In-Vehicle Integration Engineering Architecture]]
- [[08_FEIS_Engineering_Intelligence_Systems/08_Automotive_and_In_Vehicle_Systems_Intelligence/FEIS-AUTO-0001 - FDG RealityDrive Spatial Visualization Architecture|FEIS-AUTO-0001 — FDG RealityDrive Spatial Visualization Architecture]]

## Benchmarks and related projects

- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-FUTURE-0007 - FDG RealityDrive Pickup Spatial Visualization Project Handover|FPJIS-FUTURE-0007 — FDG RealityDrive pickup spatial visualization]]
- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-FUTURE-0006 - Sharkware BYD Shark 6 Infotainment Benchmark and Reverse Engineering Dossier|FPJIS-FUTURE-0006 — Sharkware BYD Shark 6 benchmark]]
- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-FUTURE-0005 - 2023 Hilux Conquest Factory Infotainment Modification Feasibility|FPJIS-FUTURE-0005 — 2023 Hilux factory infotainment feasibility]]
- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-FUTURE-0004 - FDG Automotive Thin Client and WiFi Content Delivery|FPJIS-FUTURE-0004 — Automotive thin client and Wi-Fi content delivery]]
- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-FUTURE-0002 - FDG RPM Synchronized Vehicle Sound Experience|FPJIS-FUTURE-0002 — RPM-synchronized vehicle sound]]

## Capability map

| Domain | Required evidence |
|---|---|
| Vehicle/head-unit identity | Make, model, year, market, trim, supplier, part number, OS and firmware |
| Infotainment and app runtime | Published APIs, app distribution, permissions, lifecycle and resource limits |
| Projection | Exact Android Auto/CarPlay mode and current platform policy |
| AAOS/OEM extension | OEM-published interfaces, app eligibility and approvals |
| Driver cluster | Separate OEM-authorized capability and safety-priority evidence |
| Cameras | Supported feeds, permissions, format, recording and reverse-view priority |
| Vehicle spatial visualization | Camera calibration, synchronization, pose/scene provenance, confidence, latency and compute budget |
| Audio and controls | OEM/OS audio focus, Bluetooth/USB/steering control contracts |
| Vehicle data | Authorized read-only source, unit, timestamp, freshness and provenance |
| Updates/recovery | Signed packages, compatibility gates, data preservation and rollback |
| Validation | Exact device matrix, fixtures, parked vehicle tests and independent acceptance |

## Governing boundary

A product page, emulator image, phone projection or head-unit ADB connection does not prove native OEM menu access, cluster access, camera access, vehicle signal availability or firmware modification rights. Each capability is exact-vehicle and exact-firmware evidence-bound. No ECU, transmission, BMS, ADAS, braking, steering, actuator or safety-controller write path is authorized by this branch.

Spatial reconstruction is a non-safety visualization only. Simulation, captured footage and reconstructed imagery must be labelled distinctly; unknown or occluded scene regions must not be presented as verified. This is a knowledge architecture, not a vehicle-installation or production-release approval.
