---
document_id: FEIS-AUTO-0001
title: FDG RealityDrive Spatial Visualization Architecture
created: 2026-12-12
status: PROPOSED / SIMULATOR_FIRST / EVIDENCE_GATED
owner_domain: FEIS Automotive and In-Vehicle Systems Intelligence
related: FEIS-AUTO-0000; FEIS-AUTO-INDEX-0000; FPJIS-FUTURE-0002; FPJIS-FUTURE-0004; FPJIS-FUTURE-0005; FPJIS-FUTURE-0006; FPJIS-FUTURE-0007
---

# FEIS-AUTO-0001 — FDG RealityDrive Spatial Visualization Architecture

> [[FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_Automotive_and_In_Vehicle_Systems_Intelligence/00_Automotive_and_In_Vehicle_Systems_Intelligence_Master_Index|Automotive & In-Vehicle Systems Intelligence]] → this document.

## 1. Mandate

FDG RealityDrive is a vehicle-agnostic spatial visualization capability that presents a virtual third-person view of a moving vehicle. It supports two distinct experiences:

1. **Virtual simulation:** a controllable 3D pickup in a synthetic environment, with a virtual camera that follows, orbits and tracks the vehicle.
2. **Real-vehicle reconstruction:** a later, separately gated pipeline that uses authorized camera imagery and permitted motion/position data to estimate and render a spatial scene around a real vehicle.

The visual result may resemble a drone following a vehicle, but the simulator/reconstruction camera is virtual. It is not an actual airborne drone and must never be described as physical drone footage unless a real drone was used.

RealityDrive is a visualization feature, not an ADAS, driver-monitoring, navigation, collision-warning, vehicle-control or safety system. It must not encourage a driver to watch a secondary display while driving.

## 2. REUSE / EXTEND / NEW decision

| Existing asset | Decision | Application |
|---|---|---|
| FEIS-AUTO-0000 cross-vehicle architecture | REUSE | Platform, permissions, vehicle identity, no-write, safety priority, cybersecurity and evidence gates remain governing constraints |
| FPJIS-FUTURE-0005 2023 Hilux feasibility | REUSE AS VEHICLE REFERENCE | Potential first real-vehicle candidate; no assumption of camera/API access |
| FPJIS-FUTURE-0006 Sharkware benchmark | REUSE AS PRODUCT/UX REFERENCE | Study product packaging and vehicle-variant gating only; no code/IP copying |
| FPJIS-FUTURE-0004 thin client/content delivery | EXTEND LATER | Deliver optional assets/models/content packs only after rendering performance and licensing are validated |
| FPJIS-FUTURE-0002 RPM sound | INDEPENDENT OPTIONAL INTEGRATION | May consume separately verified read-only signals; never required for spatial visualization |
| RealityDrive core | NEW | Separate spatial scene, camera rig, synchronization, reconstruction and visualization subsystem |

Do not merge this into infotainment firmware or the RPM sound subsystem. Integrate through documented interfaces.

## 3. Experience definition

### 3.1 Virtual simulator modes

- **Rear Follow:** virtual camera follows behind and above the pickup.
- **High Follow:** elevated trailing view, with a wider field of view.
- **Orbit:** camera moves around a stationary or simulated moving vehicle.
- **Overhead:** top-down virtual camera for scene inspection.
- **Cinematic Track:** smooth, authored camera path for parked/demo playback.
- **Side Tracking:** virtual camera tracks beside the vehicle.
- **Replay:** deterministic playback from recorded synthetic simulation state.

These are camera modes, not claims of real camera coverage. V0 uses a fixed synthetic environment and a simple vehicle motion model; it does not need a full driving simulator, photorealistic physics or a real pickup CAN interface.

### 3.2 Real-vehicle reconstruction modes

A later real-vehicle mode may attempt a reconstructed rear-follow or orbit view only if the input data provides sufficient scene coverage and calibration. A single forward-facing camera cannot observe the entire rear/side scene. Multi-camera access, synchronization, calibration, depth estimation and occlusion handling may be required.

The system must communicate reconstruction uncertainty. It must not invent hidden objects, road geometry, obstacles, vehicle surroundings or traffic participants as if measured. For safety-relevant ambiguity, do not render a definitive scene; mark unknown or suppress the reconstruction.

## 4. System architecture

### 4.1 Layered components

1. **Experience UI:** mode selection, playback, camera controls, privacy and clear simulation/reconstruction status.
2. **Vehicle Profile Registry:** exact make/model/year/market/trim, body geometry, wheelbase, track, dimensions, camera positions and validated configuration revision.
3. **Vehicle State Provider:** simulator state in V0; later, a narrow read-only adapter for permitted camera/motion data. All signals carry source, timestamp, unit, quality and provenance.
4. **Scene State:** world coordinate frame, vehicle pose, static/dynamic scene entities, confidence and time.
5. **Vehicle Digital Representation:** pickup mesh, dimensions, material, wheel animation and model origin.
6. **Camera Rig:** follow, offset, orbit, overhead, smoothing, collision avoidance within the synthetic scene and deterministic replay.
7. **Renderer:** scene graph, lighting, materials, shadows, post-processing and output resolution.
8. **Reconstruction Pipeline (later):** camera ingestion, calibration, synchronization, visual odometry/pose estimation, depth/scene reconstruction, temporal fusion and confidence.
9. **Recorder/Replay:** timestamped input/state events and deterministic simulator playback. Real imagery recording is disabled unless separately consented and approved.
10. **Platform Adapter:** desktop first; Android/head-unit adapter only after API, hardware and driver-distraction policy verification.
11. **Diagnostics/Quality Monitor:** frame time, dropped frames, latency, thermal/memory budget, input age, confidence and failure state.

### 4.2 Data flow

Simulator:
Synthetic Controls → Vehicle Motion Model → Vehicle Pose → Scene State → Camera Rig → Renderer → UI/Recorder.

Real reconstruction (future):
Authorized Camera/IMU/GNSS Inputs → Timestamp & Calibration Validation → Pose/Scene Estimation → Confidence Assessment → Temporal Scene State → Virtual Camera/Renderer → UI.

The renderer consumes normalized scene state. It must not directly access raw CAN, vehicle control interfaces or unrestricted camera devices.

## 5. Coordinate, timing and calibration contracts

- Adopt a documented right-handed world coordinate convention and fixed SI units (metres, seconds, radians). Document axis mapping at every engine/platform boundary.
- Define vehicle origin explicitly (recommended: ground-projected centre of rear axle for the initial pickup profile); store origin offsets and wheelbase/track/body dimensions per model.
- Represent orientation with a documented quaternion convention; avoid ambiguous Euler-angle interchange.
- Use monotonic timestamps for local sequencing. Preserve source timestamps and clock-domain metadata for external sensors.
- Never fuse asynchronous camera frames without measuring and recording timestamp offset and uncertainty.
- Store camera intrinsics, distortion model, extrinsics and calibration revision. A changed camera mount invalidates the previous calibration until revalidated.
- GNSS is not assumed accurate enough for centimetre-scale scene placement. IMU/GNSS/camera fusion is a later research task, not a V0 dependency.
- Reject stale, malformed, out-of-range or uncalibrated inputs. Show status and disable dependent output rather than silently extrapolating.

## 6. Prototype technology direction

**Provisional V0 recommendation:** Godot 4 for the interactive desktop simulator, Blender for original pickup/environment assets, and version-controlled text resources/configuration. This is a cost-conscious, replaceable starting point—not a validated performance decision. Confirm OS, GPU, RAM and driver support before locking the engine version.

Keep engine-specific code behind interfaces:
- VehicleStateProvider
- VehicleProfile
- SceneState
- CameraModeController
- RenderBackend
- ReplaySource

Do not add OpenCV, PyTorch, NeRF, Gaussian Splatting, diffusion or a cloud service to V0. Evaluate them only when a real-camera reconstruction proof of concept demonstrates a concrete need. Real-time generative reconstruction is compute-intensive and may introduce latency and hallucination risk. It is not a V0 requirement.

## 7. Vehicle profile schema

A profile must include:
- stable profile ID and revision;
- make, model, model year, market, trim and variant (unknown values remain unknown);
- body length/width/height, wheelbase, track width, ground clearance and mass only when sourced;
- model asset ID, asset licence, origin and scale;
- camera count, positions, orientations, intrinsics and calibration status only when measured/verified;
- supported state signals, source, units, rate, timestamp semantics and quality rules;
- compatible app/adapter versions and tested hardware;
- evidence links, verification date, reviewer and known limitations.

Do not populate real pickup dimensions or camera geometry from memory or generic marketing claims. Use OEM technical documentation or direct measurement and record provenance.

## 8. Requirements

| ID | Requirement | V0 acceptance evidence |
|---|---|---|
| RD-F-001 | Load a configurable pickup 3D asset | Profile-driven asset loads with documented scale/origin |
| RD-F-002 | Simulate vehicle translation and heading | Deterministic test path and reproducible state log |
| RD-F-003 | Provide Rear Follow, Orbit and Overhead modes | All modes operate and transition without camera jumps beyond agreed tolerance |
| RD-F-004 | Maintain camera target lock | Camera remains referenced to vehicle transform during motion |
| RD-F-005 | Provide smooth follow behavior | Tunable damping/offset; no unstable oscillation in test path |
| RD-F-006 | Provide replay of a synthetic run | Same input log produces repeatable pose/camera sequence within defined tolerance |
| RD-F-007 | Label synthetic content | Persistent, unambiguous SIMULATION label |
| RD-F-008 | Keep vehicle profiles data-driven | New pickup profile requires no core camera-code rewrite |
| RD-F-009 | Expose performance diagnostics | Frame time, FPS, memory and dropped-frame indicators/logs |
| RD-F-010 | Operate without network | Simulator and included assets work offline |
| RD-F-011 | Handle invalid profile/state | Clear error; no crash or silent default to an incorrect vehicle |
| RD-F-012 | Separate real-input adapter from simulator | No real vehicle connection required or attempted in V0 |
| RD-S-001 | Never issue vehicle commands | No transmit/control API or vehicle-write dependency in V0 |
| RD-S-002 | Do not present reconstruction as ground truth | Explicit REAL RECONSTRUCTION / ESTIMATED / UNKNOWN status in later mode |
| RD-S-003 | Protect factory safety functions | No vehicle integration or safety display override |
| RD-S-004 | Prevent driver distraction | V0 desktop/demo only; no in-motion head-unit display |
| RD-Q-001 | Version assets and profile schema | Schema version and migration test |
| RD-Q-002 | Preserve evidence provenance | Every real-data field has source, timestamp, unit and quality |
| RD-Q-003 | Validate licenses | Asset/software licence register before distribution |

## 9. Simulator prototype scope

### V0.1 — desktop proof of concept
- One original or properly licensed generic pickup model.
- One simple test environment: flat road, track/loop and static landmarks.
- Synthetic keyboard/gamepad input or scripted path; no physical vehicle interface.
- Vehicle motion model sufficient to move the 3D asset, not a validated dynamics/handling model.
- Rear Follow, Orbit and Overhead camera modes.
- Adjustable camera distance, height, field of view and smoothing.
- SIMULATION watermark/status, FPS and frame-time diagnostics.
- Offline execution and deterministic replay.
- Profile configuration stored separately from application code.

### V0.2 — robustness and presentation
- Side tracking and cinematic track.
- Multiple pickup profile configurations, each with explicit dimensions and asset provenance.
- Input recording, replay, reset and scenario selection.
- Camera obstruction tests within the synthetic scene.
- Performance profiling on the actual target Windows PC.
- User acceptance review of camera behavior and usability.

### Explicit exclusions from V0
No real vehicle connection, OBD dongle, CAN interface, camera feed, GPS/IMU, head-unit installation, Android Auto/CarPlay integration, cloud AI, generative video, autonomous driving, ADAS, physical drone, payment or customer release.

## 10. Real-vehicle phase gates

**R1 — Feasibility:** choose one exact pickup (model year, market, trim, head unit and camera configuration). Collect OEM documentation and owner-authorized inspection evidence. Map camera access, lawful permissions, calibration feasibility, data timing, storage and compute. Unknown is an acceptable outcome.

**R2 — Bench camera pipeline:** use test recordings or an authorized bench camera, not a moving vehicle. Validate decode, timestamps, synchronization, calibration, privacy, latency and resource use.

**R3 — Reconstruction research:** compare conventional geometry/visual odometry/depth/SLAM and learned scene reconstruction. Evaluate temporal stability, occlusion, hallucination, uncertainty and compute. Generative output is optional and must never fabricate safety-relevant scene facts.

**R4 — Parked vehicle validation:** only after owner consent, OEM/API/legal review and a written test plan. No driving while interacting with the system. Keep all vehicle interfaces read-only and physically/architecturally unable to transmit commands.

**R5 — Limited release:** only after exact-configuration test evidence, privacy/security review, driver-distraction/platform approval, thermal/resource testing and independent acceptance. This remains a non-safety visualization product.

## 11. Real reconstruction validation metrics

Before defining numerical release thresholds, capture a labelled test dataset and establish ground truth. Candidate metrics:
- end-to-end input-to-render latency (median, p95, maximum);
- camera synchronization error;
- vehicle pose error (position and orientation) against reference;
- scene/depth error where ground truth is available;
- temporal jitter and frame-to-frame instability;
- reconstruction coverage and unknown-region rate;
- hallucination/false-object rate in controlled scenes;
- dropped frames, FPS, memory, GPU/CPU load and thermal throttling;
- privacy events, data retention and deletion verification.

Do not invent pass thresholds before the sensor configuration, use case, hardware and test method are known. Thresholds must be set and justified in the R1/R2 test plan.

## 12. Safety, privacy and cybersecurity

- Clearly distinguish simulation, captured camera footage and AI/algorithmic reconstruction.
- Never market reconstructed imagery as a live physical drone feed.
- Never use the output for collision avoidance, obstacle detection, driver guidance or safety decisions.
- Do not cover or replace factory camera views, warning indicators or safety alerts.
- Default to no recording. Require explicit consent, purpose limitation, retention period and deletion for any real camera data.
- Keep real vehicle input interfaces read-only and allowlisted; no CAN transmit, ECU/TCU/BMS/ADAS/brake/steering/actuator commands, coding, flashing or clearing diagnostic data.
- Minimize location and identifiable third-party imagery; assess local privacy and data-protection requirements before field collection.
- Sign and verify software/assets; maintain dependency and licence inventory; isolate input parsers; apply FAIS review before release.

## 13. Release evidence and authority

A prototype demo is not a vehicle validation. Simulator acceptance is not real-camera acceptance. Bench verification is not OEM approval. OEM approval is not customer acceptance or payment.

Required artifacts before each gate: scope, exact configuration, requirements traceability, risk register, source/asset licences, test protocol, raw evidence, results, defects, limitations, approval record and reproducible build instructions.

This architecture authorizes V0 desktop simulator planning only. It does not authorize hardware purchase, physical vehicle connection, head-unit modification, field recording, public deployment or paid release.
