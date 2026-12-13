---
document_id: FPJIS-FUTURE-0007
title: FDG RealityDrive Pickup Spatial Visualization Project Handover
created: 2026-12-12
status: APPROVED_FOR_SCOPING_AND_SIMULATOR_PROTOTYPE_PLANNING
owner_domain: FPJIS
related: FEIS-AUTO-0000; FEIS-AUTO-0001; FEIS-AUTO-INDEX-0000; FPJIS-FUTURE-0002; FPJIS-FUTURE-0004; FPJIS-FUTURE-0005; FPJIS-FUTURE-0006
---

# FPJIS-FUTURE-0007 — FDG RealityDrive Pickup Spatial Visualization Project Handover

> [[FDG Ecosystem]] → [[20_FPJIS_FDG_Project_Intelligence_System/README|FPJIS]] → [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/README|Reference Library]] → this document.

## 1. Founder decision and project objective

Founder-directed project initiation: **Experience = both; initial vehicle platform = pickup.**

Build a virtual-drone-style vehicle-following experience in two stages:
1. A desktop 3D simulator with a pickup vehicle and virtual follow/orbit/overhead camera.
2. A later real-vehicle reconstruction capability, subject to exact vehicle, camera, API, privacy, compute and safety evidence.

The product concept is named **FDG RealityDrive**. The name is a project label, not a registered trademark claim.

## 2. Current state and authority

- REUSE existing FEIS automotive architecture and project references.
- EXTEND FEIS with the independent spatial visualization architecture FEIS-AUTO-0001.
- NEW FPJIS work package FPJIS-FUTURE-0007.
- Current authorization: scope and plan a desktop simulator prototype.
- Not authorized: purchase, installation, physical vehicle connection, real camera recording, head-unit modification, cloud service, customer rollout, payment or production deployment.
- No local Obsidian sync has been performed by this handover. GitHub is the verified remote repository destination; the user must sync/pull to local vault using their normal process.

## 3. User-facing product concept

A user selects a pickup profile and a camera experience. The 3D vehicle moves through a controlled virtual scene. The camera follows or tracks it as if filmed by a drone.

V0 modes:
- Rear Follow
- Orbit
- Overhead

Later simulator modes:
- High Follow
- Side Tracking
- Cinematic Track
- Replay

Real-vehicle reconstruction is a later mode, not a feature implied by V0. It requires sufficient authorized camera coverage, sensor calibration and time synchronization. A forward camera alone cannot provide a truthful full 360-degree reconstruction.

## 4. Technical direction

**Provisional low-cost stack:** Godot 4 desktop application + Blender for original/licensed 3D assets. Confirm actual Windows PC hardware, GPU and driver support before freezing versions. Keep the engine behind adapters so a later renderer replacement does not rewrite project logic.

Core modules:
- Experience UI and mode controller
- Vehicle profile registry
- Synthetic vehicle motion/state provider
- Scene state and coordinate transforms
- Pickup model/asset loader
- Virtual camera rig
- Renderer
- Recorder/replay
- Performance diagnostics
- Later: authorized camera ingestion, calibration, synchronization, pose estimation and reconstruction pipeline

Do not add ML inference, cloud services, OpenCV, NeRF, Gaussian Splatting or diffusion to the first prototype. Evaluate only after a measured real-camera proof of concept establishes a need.

## 5. V0.1 prototype definition

Deliver a Windows desktop demo containing:
- One generic pickup model with known asset licence.
- A simple road/track scene and static landmarks.
- Scripted movement and keyboard/gamepad control.
- Rear Follow, Orbit and Overhead views.
- Camera distance/height/FOV/smoothing controls.
- Clear SIMULATION label.
- FPS/frame-time diagnostics.
- Offline operation.
- Profile-driven dimensions, scale and vehicle origin.
- Deterministic replay of a synthetic test run.

No real vehicle data or hardware connection. This is a camera/scene visualization prototype, not a driving dynamics simulator.

## 6. Acceptance criteria

| ID | Acceptance test | Pass condition |
|---|---|---|
| AT-01 | Application startup | Runs offline on declared test PC and reports version |
| AT-02 | Vehicle asset | Correct scale/origin from profile; no unexplained deformation |
| AT-03 | Rear Follow | Maintains target and stable trailing offset through scripted turns |
| AT-04 | Orbit | Completes orbit without target loss or discontinuous jumps |
| AT-05 | Overhead | Maintains top-down framing and vehicle visibility |
| AT-06 | Mode transitions | No crash; transition behavior is repeatable |
| AT-07 | Profile change | Profile values alter geometry/camera references without core-code edits |
| AT-08 | Replay | Same synthetic log reproduces vehicle/camera sequence within documented tolerance |
| AT-09 | Labeling | Synthetic scene visibly marked SIMULATION |
| AT-10 | Diagnostics | FPS/frame time and errors are observable |
| AT-11 | Invalid data | Missing/invalid profile produces a clear error, not a false vehicle identity |
| AT-12 | No vehicle access | No OBD/CAN/vehicle-control dependency or attempted connection exists |

Numerical performance targets must be set after recording actual PC specifications and a baseline. Do not fabricate FPS guarantees.

## 7. Development work packages

### WP0 — Environment and constraints
- Record Windows version, CPU, RAM, GPU, driver and available storage.
- Confirm Godot version compatibility and Blender availability.
- Select asset licensing approach.
- Create repository structure, build/run instructions and issue log.
- Output: environment baseline and implementation decision record.

### WP1 — Scene and vehicle foundation
- Create/load a licensed generic pickup model.
- Establish SI units, coordinate convention, vehicle origin and profile schema.
- Build basic scene, lighting and ground/road.
- Output: pickup visible at correct scale in static scene.

### WP2 — Synthetic movement
- Add scripted path and keyboard/gamepad controls.
- Implement vehicle pose state and deterministic event log.
- Keep physics simple; no claim of realistic vehicle handling.
- Output: repeatable moving pickup.

### WP3 — Virtual camera rig
- Implement Rear Follow, Orbit and Overhead.
- Add tunable offsets, FOV and damping.
- Test turns, stops, resets and camera transitions.
- Output: functional drone-style simulator modes.

### WP4 — Diagnostics and replay
- Add frame-time/FPS diagnostics, structured logs and replay.
- Add invalid profile/state handling and offline test.
- Output: reproducible demo and acceptance report.

### WP5 — Real-vehicle feasibility (separate approval gate)
- Select exact pickup configuration: make/model/year/market/trim/head unit/camera suite.
- Collect OEM documentation and owner-authorized evidence.
- Establish whether camera feeds and permitted motion data are accessible.
- Assess calibration, time sync, privacy, compute, latency and legal/OEM requirements.
- Output: feasibility report and R1 decision. No physical integration unless separately approved.

## 8. Initial requirements and non-functional constraints

Refer to FEIS-AUTO-0001 for the full requirement register. Critical project constraints:
- Simulator is independent of vehicle electronics.
- All V0 state is synthetic and visibly labelled.
- No vehicle command/write path.
- No safety function, ADAS, driver guidance or obstacle warning.
- No head-unit/in-motion deployment in V0.
- Offline-first; no cloud dependency.
- Use replaceable renderer and state-provider interfaces.
- Track asset/software licences and provenance.
- Keep evidence, tests, known limitations and acceptance results with the project.

## 9. Real-vehicle phase: required proof before any build

A future pickup candidate must be specified exactly. The existing 2023 Hilux Conquest feasibility reference is a possible starting point, not a selected or approved integration target. Do not assume its original head unit exposes camera feeds or motion data.

The feasibility report must answer:
- Are camera streams exposed through documented, authorized interfaces?
- Which cameras, resolutions, frame rates, formats and timestamps are available?
- Can camera extrinsics/intrinsics be obtained or measured?
- Are GNSS/IMU or other pose sources available through permitted interfaces?
- What is the synchronization error and end-to-end latency?
- Can a stable scene be reconstructed without fabricating unobserved surroundings?
- What compute, thermal, memory, power and storage budgets are required?
- What privacy, consent, OEM, platform and legal approvals apply?

If the required data is unavailable, record NO-GO for that vehicle configuration or investigate a lawful external camera rig as a separately scoped product. Do not bypass OEM security or modify safety-critical networks.

## 10. Risks and mitigations

| Risk | Consequence | Mitigation |
|---|---|---|
| Treating generated view as actual drone footage | Misleading product claim | Persistent simulation/reconstruction labels and provenance |
| Insufficient camera coverage | Fabricated or incomplete scene | Confidence/unknown regions; no unsupported full-scene claims |
| Camera timing/calibration error | Unstable geometry and lag | Timestamp, calibration and pose validation gates |
| Compute/thermal limits | Poor frame rate or overheating | Profile on actual hardware; lower resolution/quality; benchmark |
| Vehicle interface is proprietary | Integration blocked | OEM documentation/permission gate; no bypass |
| Driver distraction | Unsafe use | Desktop/parked-only scope; platform/legal review before any in-motion UI |
| Asset licence conflict | Distribution risk | Original or properly licensed assets with retained evidence |
| Engine lock-in | Rework | State/camera/profile interfaces and replaceable renderer |
| Unverified vehicle profile | Wrong geometry/claims | Exact profile provenance and explicit UNKNOWN state |

## 11. Required handover to any coding agent

The coding agent must:
1. Read FEIS-AUTO-0000, FEIS-AUTO-0001, this FPJIS handover, FPJIS-FUTURE-0005 and FPJIS-FUTURE-0006.
2. Inventory the repository before creating or moving files.
3. Confirm the actual development PC environment and available GPU.
4. Produce an implementation plan and source/asset licence register before coding.
5. Build only WP0–WP4 unless the founder gives separate authorization.
6. Keep simulator and real-vehicle adapters separate.
7. Add automated tests for transforms, camera targeting, profile parsing and replay determinism.
8. Provide exact changed-file list, commands, test output, screenshots/video evidence, known defects and reproduction steps.
9. Never claim vehicle validation, camera access, safety compliance or real-time performance without test evidence.
10. Update this handover and the active project register with verified status only.

## 12. Definition of done for V0

V0 is accepted only when the desktop application runs on the declared PC, the pickup model is profile-driven, the three camera modes work, synthetic movement and replay are repeatable, SIMULATION status is obvious, diagnostics are available, offline operation is demonstrated, invalid states fail safely, and the test/evidence handover is complete.

A rendered screenshot alone is not acceptance. No real vehicle feature is included in V0.

## 13. Next action

The next engineering action is a local development-environment baseline (Windows/CPU/RAM/GPU/driver) and a repository inventory, followed by WP0. Once the environment is known, lock the engine/tool versions and implement the smallest vertical slice: one pickup, one track, one scripted path and one rear-follow camera.
