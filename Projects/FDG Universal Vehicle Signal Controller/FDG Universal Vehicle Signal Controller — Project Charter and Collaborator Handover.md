---
document_id: FDG-UVSC-001
title: FDG Universal Vehicle Signal Controller — Project Charter and Collaborator Handover
created: 2026-12-04
status: FOUNDER-DIRECTED CONCEPT / ENGINEERING DISCOVERY AND REQUIREMENTS BASELINE
owner: FDG Engineering / FEIS Mechanical Engineering
final_authority: Francis
architecture_authority: Nex
project_execution_authorized: discovery_and_bounded_bench_research_only
hardware_design_approved: false
pcb_fabrication_approved: false
vehicle_installation_approved: false
production_release_approved: false
supersedes: none
---

# FDG Universal Vehicle Signal Controller
## Project Charter, Technical Context and Multi-Collaborator Handover

> **Purpose:** Give every FDG collaborator a common, evidence-led understanding of the product concept, technical options, known constraints, open decisions, safety boundaries and next executable work. A collaborator must be able to continue from this document without relying on the original chat.

**Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[Projects/Projects_Master_Index|Projects Master Index]] → this document  
**Engineering authority:** FEIS Mechanical Engineering, subject to existing FEIP standards and approved engineering review.  
**Project governance:** FPJIS owns requirements, project lifecycle and acceptance; FMCIS owns collaborator allocation; FAIS independently verifies evidence and assurance; Francis retains final authority.

---

# 1. Executive summary

FDG is exploring a modular, universal vehicle signal controller. The first intended functions are:

1. **RPM-Activated Switch** — activate a configurable electrical output when measured engine speed crosses a defined RPM condition.
2. **Speed-Activated Switch** — activate a configurable electrical output when measured vehicle speed crosses a defined speed condition.
3. **OBD-II / CAN Data Interface** — optional later input source for supported live vehicle parameters and diagnostic information.
4. **Combined Configurable Controller** — future composition of direct sensor inputs and validated vehicle data into configurable logic.

The product must not depend on one ECU brand. It should support multiple signal acquisition methods through protected, replaceable input interfaces and a common processing/output platform.

The first product must remain useful without OBD-II. Direct RPM and speed sensing are the primary compatibility path. OBD-II is an optional data source, not a mandatory dependency.

**Working product family name:** FDG Universal Vehicle Signal Controller (UVSC). This is a working name, not an approved trademark or final commercial name.

## Current concept priority

| Priority | Product capability | Current disposition |
|---|---|---|
| P0 | Universal RPM-Activated Switch | First engineering target |
| P1 | Universal Speed-Activated Switch | Second engineering target |
| P2 | Read-only OBD-II/CAN data interface | Research and compatibility work |
| P3 | Combined multi-input controller | Future integration after individual functions pass acceptance |

The product is currently a concept and requirements-discovery package. No circuit, component selection, PCB, firmware, enclosure, vehicle compatibility, certification or production readiness has been verified.

---

# 2. Why this product is being developed

The initial problem is local availability: a suitable universal RPM-activated switch is not readily available to the founder locally. The intended solution is to develop an FDG-owned product that can be built, understood, repaired, adapted and improved without dependence on one supplier or ECU manufacturer.

The design should serve motorcycles and cars where technically compatible, but **universal** is a target, not a claim of immediate compatibility with every vehicle.

The product should create reusable FDG capability in:
- vehicle electrical signal acquisition;
- pulse measurement and calibration;
- configurable threshold logic;
- automotive power conditioning and protection;
- safe load switching;
- diagnostic data acquisition;
- embedded firmware, test fixtures and verification;
- reusable sensor and vehicle interface adapters.

The strategic value is a modular platform, not merely a single RPM relay.

---

# 3. Product scope and exclusions

## 3.1 Included in the concept

- Engine RPM measurement from supported direct electrical signals.
- Vehicle speed measurement from supported wheel or vehicle speed pulse signals.
- Configurable thresholds, reset thresholds and hysteresis.
- Relay and/or MOSFET output options after load requirements are defined.
- Calibration and diagnostic indication.
- Protected vehicle electrical supply.
- Optional OBD-II/CAN read-only data acquisition.
- Bench simulation, documented compatibility profiles and test evidence.
- Replaceable sensor adapters and vehicle-specific harnesses where required.

## 3.2 Explicitly excluded from initial scope

- ECU remapping, tuning, reflashing, coding or programming.
- Fuel, ignition, injector or throttle intervention.
- Safety-critical vehicle control or braking/steering intervention.
- CAN bus injection for vehicle control.
- Security access, immobilizer bypass or anti-theft defeat.
- Clearing DTCs or commanding actuators in the initial OBD scope.
- Claiming universal vehicle compatibility without a documented compatibility matrix and test evidence.
- Direct connection of MCU pins to ignition-coil primary, high-voltage ignition, VR sensor or unknown ECU wiring.
- Production installation or public road testing before electrical and functional safety gates are passed.

A later scope change requires explicit requirements, safety analysis, owner authorization and separate verification.

---

# 4. System architecture

The product should be separated into stable functional layers.

```text
 VEHICLE / SENSOR SOURCES
 ├── RPM: tach output / conditioned ignition pulse / compatible crank signal
 ├── SPEED: Hall / reed / compatible vehicle speed pulse
 └── OPTIONAL OBD-II / CAN diagnostic data
                 |
                 v
 PROTECTED INPUT INTERFACES
 ├── Input protection and current limiting
 ├── Voltage-level translation / comparator / Schmitt trigger
 ├── Isolation where electrical analysis requires it
 ├── Filtering and pulse qualification
 └── Open-circuit / short / invalid-signal detection where feasible
                 |
                 v
 COMMON MEASUREMENT SERVICES
 ├── Pulse capture / frequency measurement
 ├── RPM conversion and calibration
 ├── Speed conversion and calibration
 ├── OBD PID decode and freshness tracking (optional)
 └── Input validity / plausibility state
                 |
                 v
 CONFIGURABLE CONTROL ENGINE
 ├── Threshold / reset threshold
 ├── Hysteresis
 ├── ON/OFF, timed pulse, window and latch modes
 ├── Delay / minimum on-off time
 ├── Boolean condition composition (future)
 └── Fault handling and safe-state logic
                 |
                 v
 OUTPUT DRIVER
 ├── Protected low-side / high-side MOSFET option
 ├── Relay driver option
 ├── Fuse / current rating / transient suppression
 └── Output state feedback where practical
                 |
                 v
 EXTERNAL LOAD (defined and approved per use case)

 CONFIGURATION / SERVICE
 ├── Local buttons / display (candidate)
 ├── BLE / wired configuration (candidate)
 ├── Calibration and diagnostics
 └── Firmware update and rollback controls (future)
```

The signal interface, control logic and output driver must remain separate. This is necessary for vehicle compatibility, testability, fault containment and future replacement of components.

## 4.1 Shared controller versus separate products

Preferred direction: a common controller core with configurable input modules and output options. Do not force all input types onto one unprotected connector or assume they share voltage levels.

The first prototype may use separate RPM and speed input boards or harnesses if that reduces risk and accelerates verification. The later PCB may consolidate only after electrical requirements are understood.

---

# 5. RPM-Activated Switch — first product

## 5.1 Functional definition

The RPM switch measures a supported pulse source, estimates engine speed, compares the result with configured control conditions and changes a separate output state.

Example functional requirement:

- RPM activation threshold: 8,000 RPM.
- RPM reset threshold: 7,500 RPM.
- Output: ON when valid measured RPM is at or above 8,000 RPM; OFF when valid RPM is at or below 7,500 RPM.
- Between the thresholds, retain the prior state to prevent output chatter.
- Invalid or lost signal: enter the configured safe state; default concept is output OFF.

The values above are an illustrative demonstration only. They are not approved default settings or a recommended operating limit for any engine.

## 5.2 Candidate RPM signal sources

| Source | Characteristics | Design implication | Status |
|---|---|---|---|
| ECU tachometer output | May provide a conditioned pulse output | Determine voltage, polarity, pulse count and output drive capability from source documentation/measurement | Candidate |
| Ignition coil primary | High-energy inductive switching waveform | Never connect directly to MCU. Requires a purpose-designed protected sensing interface, isolation/attenuation and transient analysis | High-risk candidate |
| CDI ignition signal | Waveform and voltage vary by CDI/vehicle | Requires vehicle-specific electrical characterization and protected adapter | Unverified |
| Crankshaft position sensor (VR) | Bipolar analog waveform with amplitude/frequency variation | Requires differential VR conditioner and threshold behavior validated across cranking and high RPM | Candidate |
| Hall-effect crank/cam sensor | May be open-collector or push-pull; supply and levels vary | Requires verified pull-up, voltage translation and protection | Candidate |
| ECU data/OBD RPM | ECU reports a decoded parameter if supported | Optional software/data path; polling delay and stale data must be managed | Later option |

**Critical:** “RPM signal” is not one universal electrical standard. Each source needs a documented input profile, safe measurement method and compatibility test. Never assume wire colour, connector pinout or signal amplitude.

## 5.3 RPM calculation

If the input interface produces a valid pulse frequency:

[
RPM = rac{f 	imes 60}{PPR}
]

Where:
- (f) = measured pulse frequency in pulses per second (Hz);
- (PPR) = pulses counted per crankshaft revolution for the selected source configuration.

PPR is not necessarily one. It depends on source location, engine cycle, number of cylinders, ignition architecture, wasted-spark arrangement, coil arrangement, ECU tach output and signal definition.

The firmware must expose a documented calibration/configuration value and must not silently assume a universal pulses-per-revolution setting.

Alternative period measurement:

[
RPM = rac{60}{T 	imes PPR}
]

Where (T) is the measured time between pulses in seconds. The implementation should select a measurement method appropriate to low-speed resolution, high-speed pulse rate, noise and MCU timer capability.

## 5.4 RPM operating modes

Proposed modes:
- **Threshold mode:** ON above threshold; OFF below reset threshold.
- **Window mode:** ON only while RPM is inside a configured band.
- **Pulse mode:** produce a configured pulse when a threshold crossing occurs.
- **Delay mode:** require threshold to remain true for a defined duration before activation.
- **Latch mode:** hold state until a separate reset condition or power cycle, only where explicitly configured.

Do not implement all modes before the basic threshold behavior is proven. Each mode requires a precise state-transition table and test cases.

## 5.5 RPM acceptance requirements to define

- Supported RPM range and accuracy.
- Minimum pulse width and maximum pulse frequency.
- Input voltage and transient envelope per adapter.
- PPR configuration range.
- Update latency and display refresh.
- Noise rejection and false-trigger rate.
- Behavior during cranking, rev limiting, deceleration fuel cut and signal dropout.
- Threshold repeatability and hysteresis.
- Power interruption and brownout behavior.

Numerical limits remain TBD until source profiles and target vehicle classes are selected.

---

# 6. Speed-Activated Switch — second product

## 6.1 Functional definition

The speed switch measures valid wheel/vehicle pulses, converts pulse frequency to vehicle speed using calibrated geometry and pulse count, then applies threshold and reset logic.

Illustrative example:
- Activation: 60 km/h.
- Reset: 55 km/h.
- Output ON at or above 60 km/h; OFF at or below 55 km/h.
- Invalid/lost sensor signal: safe state OFF.

These are example values, not a recommended operating condition.

## 6.2 Candidate speed sources

| Source | Characteristics | Design implication |
|---|---|---|
| Hall-effect wheel sensor | Digital pulses, often magnet/target based | Determine sensor supply, output topology, air gap, pulse count and environmental protection |
| Reed switch | Contact closure from magnet | Debounce and maximum pulse-rate capability must be evaluated |
| OEM wheel speed sensor | May be active Hall or passive VR; ABS-related sensors can have vehicle-specific signaling | Do not tap or load safety-critical ABS circuits without approved electrical design and vehicle-specific review |
| ECU speed output | Conditioned pulse or digital data if provided | Verify signal level and pulse calibration |
| OBD-II vehicle speed PID | Standard PID where supported | Read-only data source; lower update rate and diagnostic session constraints may affect switching latency |

## 6.3 Speed calculation

[
V_{km/h} = rac{f 	imes C 	imes 3.6}{N}
]

Where:
- (f) = pulse frequency (Hz);
- (C) = effective rolling circumference in metres;
- (N) = pulses per wheel revolution.

Calibration must account for the actual sensor target/pulse count and effective rolling circumference. Tire nominal dimensions are not a substitute for measured rolling circumference when accuracy matters.

Example only: if circumference is 1.90 m, there are 4 pulses per wheel revolution, and pulse frequency is 35 Hz:

[
V = rac{35 	imes 1.90 	imes 3.6}{4} = 59.85 km/h
]

The result is a calculation example, not a tested product reading.

## 6.4 Speed acceptance requirements to define

- Supported speed range and accuracy.
- Pulse frequency range and minimum pulse width.
- Wheel circumference calibration range.
- Pulses-per-revolution configuration.
- Low-speed resolution and zero-speed detection.
- Update latency and threshold response.
- Debounce/noise rejection.
- Behavior during reverse travel if the sensor cannot identify direction.
- Behavior when sensor signal is lost or wheel lock/slip causes a mismatch.

---

# 7. Optional OBD-II / CAN data interface

## 7.1 Why it is relevant

The founder supplied an XDA article describing a low-cost ESP32-C6 OBD-II reader. It demonstrates a useful architectural option: acquire standardized diagnostic data through an OBD connector, decode it and expose the data to another application.

Reference:
- XDA Developers, “I built a cheap ESP32-powered OBD into my car, and it shows me what my dashboard doesn't,” published 2026-12-03: https://www.xda-developers.com/added-cheap-obd-into-my-car-and-it-shows-me-what-my-dashboard-doesnt/
- Syndicated article copy used for accessible extraction: https://khanlist.com/story/i-built-a-cheap-esp32-powered-obd-into-my-car-and-it-shows-ed3e1eba

The article is a reference implementation, not a validated FDG design or an endorsement of the author's hardware for production.

## 7.2 Article implementation details (reported, not independently reproduced by FDG)

| Item | Reported implementation |
|---|---|
| MCU | ESP32-C6 development board |
| Board price | Approximately US$6 for the board, as reported by the article; not a current FDG BOM quotation |
| CAN controller | ESP32-C6 integrated TWAI/CAN-compatible controller |
| Physical bus interface | External CAN transceiver required |
| Power | Vehicle 12V stepped down to 5V using a buck converter |
| Connector | OBD-II/J1962 plug |
| Wireless | Bluetooth Low Energy (BLE) |
| App compatibility | ELM327-style command emulation used to communicate with compatible OBD apps |
| CAN settings | Article's tested setup used 500 kbit/s and 11-bit identifiers |
| Long responses | Multi-frame responses were assembled for values such as VIN |
| Known limitations | No sleep function, no K-Line/J1850 support, BLE-only, hardcoded 12V reading, vehicle-specific restrictions and incomplete app compatibility |

The 500 kbit/s / 11-bit setup is the article's tested configuration, not a universal setting for every OBD-II vehicle or every CAN network.

The ESP32-C6 does not have Bluetooth Classic BR/EDR; it supports BLE. Some apps/adapters expect Bluetooth Classic SPP. BLE compatibility must be tested with the exact target app and firmware.

## 7.3 Standard OBD-II parameters worth evaluating

The following are standardized examples in SAE J1979/ISO 15031 Mode 01 where supported. Availability is vehicle-dependent. The ECU's supported-PID bitmap must be queried rather than assuming all parameters exist.

| Parameter | Mode 01 PID | Typical decoding | Potential FDG use |
|---|---:|---|---|
| Engine RPM | 0C | (((A 	imes 256)+B)/4) RPM | RPM source |
| Vehicle speed | 0D | (A) km/h | Speed source |
| Coolant temperature | 05 | (A-40) °C | Temperature-triggered logic (future) |
| Calculated engine load | 04 | (100A/255)% | Monitoring / future condition |
| Throttle position | 11 | (100A/255)% | Monitoring / future condition |
| Intake air temperature | 0F | (A-40) °C | Monitoring |
| Intake manifold absolute pressure | 0B | (A) kPa | Monitoring; not the same as boost pressure |
| Control module voltage | 42 | (((A 	imes 256)+B)/1000) V | Monitoring where supported |

Additional diagnostic services:
- Mode 03: stored emission-related DTCs.
- Mode 02: freeze-frame data.
- Mode 09 PID 02: VIN where supported.
- Mode 09 PID 04: calibration identification where supported.
- Mode 06: on-board monitoring test results; interpretation and availability vary.

Do not claim generic OBD-II provides all misfire counters, ABS/airbag data, parking sensor controls, oil condition, fuel trim variants or manufacturer-specific parameters. Many are enhanced/OEM-specific or unavailable through generic OBD.

**Voltage warning:** The XDA author's reported adapter-voltage value was hardcoded at 12.0 V and therefore was not a measurement. FDG must never display simulated, defaulted or hardcoded values as live measured vehicle data. If voltage is required, measure it through a separate calibrated and protected ADC path, with accuracy and calibration evidence.

## 7.4 OBD-II connector and network notes

For a conventional 16-pin J1962 connector:
- Pin 16: vehicle battery positive supply (verify vehicle implementation and protect the device).
- Pins 4 and 5: chassis/signal grounds as defined by the connector.
- Pins 6 and 14: CAN High and CAN Low for common ISO 15765-4 CAN implementations.
- Pin 7: K-Line on applicable vehicles.
- Other pins may be manufacturer-specific or used for additional networks.

Do not assume every vehicle exposes the same protocol or connector implementation. Some newer vehicles use gateway restrictions or additional network arrangements. Motorcycles may use a manufacturer-specific diagnostic connector and protocol rather than a standard J1962 connector.

A direct CAN interface requires an appropriate external transceiver between MCU TWAI/CAN logic and CANH/CANL. The transceiver must be selected for automotive electrical conditions, voltage compatibility, protection and target network. A generic development transceiver is not automatically production-suitable.

Do not add a 120-ohm termination resistor when connecting as a node to an already terminated vehicle CAN bus unless the specific network design explicitly requires it. Avoid loading, shorting, or disturbing the vehicle network.

## 7.5 OBD software architecture

Preferred separation:

```text
OBD APPLICATION / CONFIGURATION
            |
            v
VEHICLE PROFILE + CAPABILITY DISCOVERY
            |
            v
OBD SERVICE / PID REQUEST MANAGER
            |
            v
TRANSPORT ABSTRACTION
  ├── CAN / TWAI + CAN transceiver
  ├── BLE to external ELM327-compatible adapter
  └── Future K-Line / other approved adapter
            |
            v
PROTOCOL / ISO-TP / RESPONSE ASSEMBLY
            |
            v
PID DECODER + DTC DECODER
            |
            v
VALIDATED TELEMETRY RECORD
  ├── value
  ├── unit
  ├── source / PID
  ├── timestamp
  ├── validity
  ├── stale / timeout state
  └── vehicle profile
```

Do not bind the controller logic directly to a BLE library, a particular adapter or a single MCU. Keep transport and decoding replaceable.

## 7.6 Read-only boundary

Initial FDG OBD scope is read-only at the vehicle-function level:
- allowed: standard diagnostic information requests, supported-PID discovery, live data reads, DTC reads, freeze-frame reads and identification reads where permitted;
- prohibited: ECU programming, coding, writes, actuator tests, output controls, security access, immobilizer operations and DTC clearing.

A read request still transmits frames onto the vehicle bus. “Read-only” means FDG does not issue commands intended to change ECU configuration or vehicle operation. It does not mean the bus is electrically silent.

Implement allowlisted services/PIDs. Reject all other commands by default. Keep diagnostic polling bounded and non-disruptive. Do not continuously flood the bus.

## 7.7 OBD data quality and activation safety

An OBD value must not drive an output unless:
- the vehicle responds with a valid, correctly decoded response;
- the PID is supported by that vehicle;
- the value passes range and plausibility checks;
- the timestamp is within an approved freshness limit;
- the response sequence is complete where multi-frame;
- communication timeout and bus-off states are detected;
- the control policy defines the behavior on stale, invalid or missing data.

OBD polling can introduce latency and timing variability. Direct RPM/speed sensing is preferred for fast threshold switching where deterministic response is required. OBD-derived activation is a separate mode and must be tested for worst-case latency and missed updates.

---

# 8. MCU and hardware platform options

No MCU or transceiver is selected yet. The XDA article is one reference, not the final platform decision.

| Candidate | Strengths | Constraints / questions |
|---|---|---|
| ESP32-C6 | BLE, integrated TWAI controller, accessible development ecosystem | BLE only; external CAN transceiver; automotive power/EMC design remains external; exact timer/interrupt performance to verify |
| Original ESP32 | BLE and Bluetooth Classic support on appropriate variant; broad ecosystem | CAN/TWAI implementation and silicon variant must be checked; not every ESP32 board has the same interface |
| STM32 family | Broad timer/input-capture and automotive/industrial MCU options | Part selection, toolchain, wireless interface and development complexity |
| Split MCU + communications module | Separates deterministic control from wireless/app services | More hardware/software complexity; may improve isolation and fault containment |

Selection criteria:
- pulse capture performance and timer peripherals;
- interrupt latency and deterministic control;
- operating voltage and I/O tolerance;
- memory and firmware update requirements;
- BLE / Bluetooth Classic / Wi-Fi needs;
- CAN controller availability;
- development/debug tooling;
- component availability and lifecycle;
- power consumption and sleep/wake behavior;
- cost and manufacturability;
- security update and rollback support.

The controller must not depend on cloud access or an active mobile phone for its basic switching function.

---

# 9. Automotive power and electrical protection

A vehicle nominal “12V” system is not a stable 12.0V laboratory supply. The design must account for operating variation and transients before any vehicle connection.

Required engineering analysis:
- reverse battery / reverse polarity;
- load dump and alternator transients;
- inductive switching transients;
- cold crank / brownout;
- jump-start and overvoltage conditions;
- conducted and radiated EMI;
- ESD at connectors;
- ground offsets and ground-loop paths;
- temperature, vibration, moisture and connector retention;
- standby current and battery drain;
- fuse coordination and wiring gauge;
- output short circuit, overload and thermal dissipation.

Potential protection blocks (not final component selections):
- input fuse or protected supply path;
- reverse-polarity protection;
- automotive-rated TVS/transient protection selected from a documented envelope;
- automotive-rated buck regulator with appropriate input range;
- filtering and brownout supervision;
- protected input clamp/current-limiting;
- output flyback/transient suppression appropriate to the load;
- watchdog and safe startup behavior.

Do not copy a hobby buck converter or a generic dev-board power circuit into a production vehicle design without a documented transient and thermal assessment.

Relevant standards to investigate for applicability include ISO 7637-2, ISO 16750-2, CISPR 25 and the relevant ESD/EMC requirements for the intended market and product classification. This list is a research starting point, not a claim of compliance or a complete regulatory determination. FLIS should review market-specific legal and product obligations before commercial release.

---

# 10. Output stage and fail-safe behavior

Candidate output types:
- relay contact output;
- low-side MOSFET output;
- high-side protected switch;
- logic-level output for an approved external controller.

Each output needs a defined load type, continuous current, inrush current, inductive behavior, switching frequency, thermal environment, connector, wire gauge and fuse. No current rating is approved yet.

Default design principles:
1. Output is de-energized/OFF during boot, reset, firmware crash, watchdog reset, invalid configuration and invalid signal unless a separately justified safe-state analysis says otherwise.
2. A control output must not directly interrupt engine ignition, fuel, throttle, ABS, braking, steering, lighting required for road legality, or another safety-critical system.
3. Output-driver failure must not create an uncontrolled vehicle action.
4. Inductive loads require appropriate suppression.
5. Relay and MOSFET outputs must have electrical isolation/protection as required by the load and vehicle architecture.
6. The output state should be observable for diagnostics where practical.
7. Provide a hardware means to isolate the load during commissioning and test.

Potential applications such as shift lights, auxiliary indicators, data logging triggers or non-critical accessories are more suitable early test loads than vehicle-control functions.

---

# 11. User interface and configuration

Candidate interface:
- small OLED or segmented display;
- three physical buttons;
- local configuration without a phone;
- optional BLE service interface for calibration and diagnostics;
- protected configuration storage with defaults and integrity checks.

Initial user-configurable parameters:
- input type/profile;
- pulses per revolution or pulses per distance;
- wheel circumference;
- activation threshold;
- reset threshold / hysteresis;
- operating mode;
- delay and pulse duration;
- output polarity/mode where electrically supported;
- units (RPM, km/h);
- diagnostic view and signal validity.

Configuration must be validated before use. Out-of-range or corrupted values must not be silently accepted. Provide a restore-defaults path and a clear indication of uncalibrated state.

Bluetooth must not be required for normal operation. If wireless configuration is implemented, authentication, pairing, command authorization, firmware update integrity and privacy need an explicit security design.

---

# 12. Open-source-first discovery and reuse assessment

The repository's universal open-source-first rule applies. Before writing a protocol stack or embedded library from scratch, inspect relevant upstream implementations and record REUSE / EXTEND / MERGE / REPLACE / NEW with evidence.

Initial research candidates discovered for this handover:

| Candidate | What it may provide | Current disposition |
|---|---|---|
| XDA ESP32-C6 OBD build | Practical reference for ESP32-C6, TWAI, external transceiver, BLE and ELM327-style emulation | RESEARCH REFERENCE ONLY; no source/license/build acceptance yet |
| `lahirunirmalx/esp-obd-ii` | ESP-IDF component with OBD PID/DTC decoding, supported-PID maps, ELM327 BLE/SPP and direct TWAI options | CANDIDATE FOR REVIEW; verify exact pinned revision, license, architecture, tests, target compatibility and hardware status before adoption |
| `excieve/odographe` | ESP32-C6 OBD telemetry logging, BLE adapter connection, local buffering and later sync | REFERENCE ONLY; specific tested adapter and Peugeot vehicle profile; not a universal direct-CAN implementation |
| `OCTAVE` | Broader multi-protocol adapter concept including CAN, K-Line and J1850 | RESEARCH REFERENCE ONLY; inspect maturity, hardware and license before use |
| ELM327-compatible adapters | Existing commercial OBD transport option | BENCHMARK / COMPATIBILITY REFERENCE; adapter quality and clone behavior vary |

Links:
- https://github.com/lahirunirmalx/esp-obd-ii
- https://components.espressif.com/components/lahirunirmalx/esp_obd_ii
- https://github.com/excieve/odographe
- https://github.com/RobDeGeorge/OCTAVE

No candidate has been adopted, pinned, installed, compiled or validated by this knowledge update. Search current upstream sources, releases, issues, license files and tests before deciding. Do not infer license from a repository description. Do not copy code until license and dependency compatibility are reviewed.

---

# 13. Motorcycle compatibility and Yamaha TFX 150 / JUKEN 5+ investigation

The founder has a Yamaha TFX 150 motorcycle using a JUKEN 5+ ECU with Bluetooth and USB connectivity. This is a potential reference test platform, not proof of generic OBD-II compatibility.

Investigate, without assuming:
1. Whether JUKEN 5+ exposes live RPM or another telemetry stream through its documented USB/Bluetooth interface.
2. Whether a tachometer output is available from the ECU or motorcycle harness.
3. Whether the TFX 150 has a diagnostic connector and which protocol/pinout it uses.
4. Whether the ECU's communication interface is documented and permitted for read-only use.
5. Whether direct Hall/VR/ignition pickup is a more reliable independent RPM source.
6. Whether a safe wheel-speed sensor can be added without interfering with OEM systems.
7. Whether the exact JUKEN 5+ software supports export/logging or documented read-only telemetry.

Do not reverse engineer, connect to, or transmit on unknown ECU pins without electrical identification and safe bench characterization. Do not assume a car J1962 connector or standard OBD PID set exists on this motorcycle.

The FDG controller should remain independent of JUKEN. JUKEN may become one supported adapter only if the interface is documented, tested and approved.

---

# 14. Safety, security and engineering assurance

## 14.1 Vehicle integration safety

Before connecting to any live vehicle:
- identify the exact signal source and connector pin using reliable documentation;
- establish voltage range, polarity, waveform, source impedance and transient exposure;
- use a current-limited bench setup first;
- protect the test harness with suitable fusing;
- use an isolated or appropriately protected measurement instrument;
- ensure the controller cannot back-feed the OEM circuit;
- prove the output is disconnected or driving a safe dummy load;
- inspect wiring retention, insulation, abrasion and heat exposure;
- document the test vehicle, configuration and approval.

No public-road test is permitted as an initial development method. Start on a bench with signal simulation and dummy loads. Vehicle testing, if later authorized, must be controlled, non-interfering and conducted by a qualified person in a safe environment.

## 14.2 Firmware and data integrity

- Use hardware timer/input-capture where practical rather than relying on imprecise blocking loops.
- Keep interrupt routines short and bounded.
- Separate measurement from display and wireless tasks.
- Use watchdog supervision.
- Validate configuration and provide safe defaults.
- Detect stale/missing OBD data.
- Record units and source identity with each value.
- Avoid reporting hardcoded or inferred values as measurements.
- Preserve fault logs sufficient to diagnose reset, signal loss and output state.
- Provide a defined firmware update and rollback plan before release.

## 14.3 Security

Wireless configuration must not permit unauthorized output changes. Vehicle communication must use an allowlist of read operations. Do not expose raw CAN transmit controls to a general user interface. No credentials, private vehicle logs or personal identifiers should be committed to the public repository.

---

# 15. Verification strategy and acceptance gates

The product advances by evidence, not by design-document completion.

## Gate 0 — Requirements and source discovery

Deliver:
- target vehicle classes and use cases;
- product requirement specification;
- signal-source inventory;
- existing product/library comparison;
- REUSE / EXTEND / MERGE / REPLACE / NEW decision;
- electrical risk register;
- unresolved decision list.

Exit criteria: owner-reviewed requirements and bounded prototype scope.

## Gate 1 — Signal acquisition bench proof

RPM:
- simulate pulses across proposed frequency range;
- compare measured frequency/RPM against calibrated reference;
- vary pulse width, amplitude and noise within the defined input envelope;
- test missing pulses, extra pulses, bounce and invalid waveform.

Speed:
- simulate wheel pulses;
- verify circumference/PPR conversion;
- test low-speed and high-speed resolution;
- test pulse dropouts and bounce.

Exit criteria: repeatable measurement evidence and declared error/latency limits.

## Gate 2 — Control logic proof

Test:
- threshold crossing;
- reset threshold and hysteresis;
- threshold chatter;
- delay and timed pulse;
- window mode;
- invalid input;
- signal loss;
- power interruption;
- watchdog reset;
- corrupted configuration;
- simultaneous input changes.

Exit criteria: deterministic state transitions and fail-safe output behavior.

## Gate 3 — Output-stage proof

Use dummy loads first. Verify:
- output voltage/current and thermal behavior;
- inductive load suppression;
- short circuit and overload behavior;
- fuse operation;
- reset/boot safe state;
- output isolation and back-feed prevention.

Exit criteria: measured output performance against the approved load specification.

## Gate 4 — Vehicle interface proof

Test each vehicle/signal profile separately. Record:
- make/model/year/engine where authorized;
- ECU/sensor source;
- wiring diagram/source;
- measured signal envelope;
- configuration/PPR;
- test equipment and calibration;
- measured results;
- failure behavior;
- compatibility limitations.

Exit criteria: a documented compatibility entry, not a generalized universal claim.

## Gate 5 — OBD interface proof (separate optional stream)

- query supported PID map;
- decode only supported standard PIDs;
- validate formula against a trusted scan tool;
- test response timeout, multi-frame assembly and malformed responses;
- verify BLE interoperability with named apps/adapters;
- confirm no prohibited ECU write or actuator commands can be sent;
- measure bus load/polling behavior;
- measure standby current and sleep/wake behavior;
- verify actual voltage measurement if displayed.

Exit criteria: named vehicle + adapter + protocol compatibility evidence and read-only security review.

## Gate 6 — Product acceptance

- complete hardware and firmware source;
- BOM and approved alternates;
- schematic and PCB files;
- enclosure and harness drawings;
- assembly and calibration procedure;
- safety and electrical test reports;
- firmware release and rollback instructions;
- user guide and limitations;
- independent review;
- founder acceptance.

No gate is passed merely because its documentation exists.

---

# 16. Collaborator work packages

FMCIS should allocate the following bounded packages to available qualified collaborators. One accountable owner per package; independent review for material engineering decisions. Parallel work is allowed only where dependencies do not conflict.

## WP-01 — Requirements and use-case definition

**Objective:** Convert the founder's product intent into testable requirements.

**Tasks:**
- define first target use cases and target vehicle classes;
- define required RPM/speed ranges, response latency, accuracy and outputs;
- distinguish shift-light/indicator use from accessory load switching;
- define user configuration and calibration workflow;
- produce functional and non-functional requirements;
- list assumptions and owner decisions.

**Deliverables:** requirements specification, traceability matrix, open-decision register.

**Acceptance:** each requirement is measurable or explicitly marked TBD with an owner and resolution method.

## WP-02 — RPM input engineering

**Objective:** Compare candidate RPM signal sources and design a safe bench interface concept.

**Tasks:**
- research tach outputs, ignition pulse, CDI and VR/Hall crank sensors;
- identify waveform, voltage and frequency concerns;
- evaluate input conditioning and isolation approaches;
- propose a bench signal generator/test fixture;
- define measurement method and PPR calibration;
- identify risks of loading or back-feeding OEM circuits.

**Deliverables:** signal-source comparison, block schematic, input envelope requirements, test plan.

**Acceptance:** no direct MCU connection to unknown/high-energy signals; every proposed interface has a documented protection rationale.

## WP-03 — Speed input engineering

**Objective:** Define wheel/vehicle pulse acquisition and calibration.

**Tasks:**
- compare Hall, reed, OEM speed pulse and OBD speed;
- define sensor topology and conditioning needs;
- define circumference and pulse-count calibration;
- analyze low-speed resolution, pulse dropout and reverse direction;
- define bench simulation and reference measurement.

**Deliverables:** speed input specification, calculation test vectors, calibration procedure.

**Acceptance:** equations, units and test vectors independently checked.

## WP-04 — MCU and embedded architecture

**Objective:** Select an MCU/platform based on requirements, not popularity.

**Tasks:**
- compare ESP32-C6, original ESP32 variants and suitable STM32 options;
- check timer/input capture, interrupt, memory, wireless, CAN and power features;
- define measurement, control, UI and communications task separation;
- define watchdog, configuration persistence, diagnostics and safe startup;
- produce architecture decision record.

**Deliverables:** comparison matrix, platform recommendation, firmware architecture, build/test plan.

**Acceptance:** source-backed feature claims, target board and toolchain identified; no purchase or final component commitment until approval.

## WP-05 — Automotive power and protection

**Objective:** Establish electrical operating envelope and protection architecture.

**Tasks:**
- determine intended 12V/24V scope (not yet decided);
- analyze reverse polarity, load dump, cold crank, transients, ESD, EMI and thermal needs;
- compare automotive-qualified regulators and protection devices;
- define standby current and sleep/wake requirement;
- calculate fuse and conductor requirements after output loads are defined.

**Deliverables:** power-tree block diagram, threat/transient matrix, candidate BOM with datasheets, validation plan.

**Acceptance:** no hobby-board supply circuit treated as production design; all component ratings trace to requirements and datasheets.

## WP-06 — Output driver engineering

**Objective:** Design a safe configurable output stage for explicitly defined non-critical loads.

**Tasks:**
- obtain load class, current, inrush, inductive behavior and duty cycle;
- compare relay, low-side MOSFET and protected high-side switch;
- design fault handling, suppression and output feedback;
- specify fuse, connectors, wiring and thermal limits;
- prohibit safety-critical vehicle intervention.

**Deliverables:** output requirements, driver topology, load test procedure.

**Acceptance:** safe-state and overload behavior demonstrated on bench dummy loads.

## WP-07 — OBD-II/CAN feasibility and reuse

**Objective:** Determine whether and how OBD-II belongs in a later module.

**Tasks:**
- inspect XDA reference and candidate open-source libraries;
- inspect exact upstream source, license, maintenance, tests and hardware status;
- map standard OBD services/PIDs and supported-PID discovery;
- compare direct TWAI/CAN versus BLE ELM327 adapter transport;
- define allowlisted read-only protocol layer;
- evaluate CAN transceiver and vehicle power interface;
- document motorcycle limitations separately.

**Deliverables:** REUSE / EXTEND / MERGE / REPLACE / NEW decision record, protocol architecture, candidate bill of materials, compatibility test plan.

**Acceptance:** no claim of universal OBD compatibility; no library adoption without pinned-source/license/test review.

## WP-08 — Test engineering and independent assurance

**Objective:** Create a testable acceptance baseline and independently challenge the proposed design.

**Tasks:**
- review requirements traceability;
- design pulse simulation and dummy-load fixtures;
- write RPM/speed calculation test vectors;
- create fault injection and negative tests;
- review safe-state, back-feed, noise and brownout cases;
- inspect source, test coverage and reproducibility after implementation.

**Deliverables:** verification matrix, test fixture specification, independent review findings, evidence register.

**Acceptance:** tests trace to requirements and produce repeatable evidence. Follow mandatory [[22_FDG_Audit_Intelligence_System/10_System_and_Software_Audit/FAIS-SSA-1001 - Evidence-First Software Defect Diagnosis and Minimal Repair Protocol|FAIS-SSA-1001 v1.1]] for software defect diagnosis and repair.

## WP-09 — Yamaha TFX 150 / JUKEN 5+ compatibility investigation

**Objective:** Establish whether this motorcycle can be a safe reference platform and identify the least invasive data source.

**Tasks:**
- collect official JUKEN 5+ manuals and wiring/interface documentation;
- identify documented telemetry outputs;
- investigate tach output and sensor alternatives;
- map diagnostic connector only from reliable documentation and measurement;
- do not transmit unknown commands or probe unknown pins live;
- prepare a read-only compatibility report.

**Deliverables:** source-backed interface map, compatibility status, safe test method and unresolved questions.

**Acceptance:** no assumption that JUKEN is OBD-II or that the motorcycle is standard OBD-II compliant.

---

# 17. Responsibility and decision boundaries

| Role | Responsibility |
|---|---|
| Francis | Founder, product direction, strategic approval, target use-case decisions and final acceptance |
| Nex | Architecture authority, orchestration, challenge assumptions, integrate evidence and maintain cross-package coherence |
| FEIS Mechanical Engineering | Engineering meaning, signal/electrical design review and domain-specific requirements |
| FPJIS | Project requirements, blueprint/work packages, lifecycle, validation and project acceptance |
| FMCIS | Collaborator selection, ownership, dependencies, handover and coordination |
| FAIS | Independent audit, defect assurance and verification; does not silently implement its own findings |
| FSIS | Security review for wireless, firmware update and vehicle communication interfaces |
| FLIS | Licensing, product claims, regulatory and commercial release applicability review |
| Assigned collaborators | Execute only their bounded work package and return source-backed evidence |

No collaborator may change another package's owned files or approve their own material design as independent reviewer. A missing authority or conflicting requirement must be escalated, not guessed.

---

# 18. Open founder decisions

These decisions are not silently resolved by this document.

| ID | Decision required | Why it matters | Current state |
|---|---|---|---|
| D-01 | Initial supply scope: 12V only or 12V/24V | Power architecture, protection and testing | OPEN |
| D-02 | First RPM input target | Determines signal conditioning and first harness | OPEN |
| D-03 | First speed input target | Determines sensor and calibration approach | OPEN |
| D-04 | Initial output type and load rating | Determines relay/MOSFET and protection | OPEN |
| D-05 | Display/buttons vs configuration-only interface | PCB, enclosure and firmware scope | OPEN |
| D-06 | BLE requirement in first prototype | MCU and security architecture | OPEN |
| D-07 | First reference vehicle(s) | Compatibility and test evidence | OPEN |
| D-08 | OBD-II module priority after direct RPM/speed | Prevents premature integration | PROPOSED: later optional module |
| D-09 | Whether first prototype is separate RPM/speed units or one shared controller | Build complexity and schedule | OPEN |
| D-10 | Intended output applications | Safety analysis and load definition | OPEN |

Do not select final components or order a production PCB until the decisions affecting the design are resolved.

---

# 19. Immediate next actions

Recommended sequence:

1. Read this handover and the current FEIS Mechanical / FPJIS / FMCIS / FAIS authorities.
2. Create a source and evidence inventory for the XDA article and candidate OBD libraries.
3. Complete WP-01 requirements and WP-02/WP-03 signal-source comparison.
4. In parallel, complete bounded MCU/platform and power-protection research.
5. Produce a proposed system requirements specification and interface control document.
6. Have a separate qualified reviewer challenge the signal conditioning, vehicle electrical safety and output-stage assumptions.
7. Obtain founder decisions for D-01 through D-10 as needed.
8. Only then prepare the detailed schematic, bench fixture and prototype work package.

**Do not jump directly to PCB design or vehicle installation.** The most consequential unknowns are the electrical characteristics of supported RPM/speed sources, required output loads, automotive transient protection and the target vehicle compatibility boundary.

---

# 20. Required collaborator handover format

Every collaborator must return:

1. Work package ID and assigned owner.
2. Exact repository commit / source revision reviewed.
3. Sources inspected (official datasheets, manuals, standards, upstream source).
4. Facts verified, assumptions, calculations and unknowns separated.
5. REUSE / EXTEND / MERGE / REPLACE / NEW disposition where applicable.
6. Files/artifacts produced and exact paths.
7. Tests performed, environment, instruments and calibration status.
8. Results with raw evidence or reproducible test vectors.
9. Risks, unresolved questions and owner decisions required.
10. Next executable action and dependencies.
11. What was **not** done (no hardware build, no vehicle test, no install, no production validation, as applicable).

Never report a proposed schematic as tested hardware, a successful compile as vehicle validation, a standard PID as supported by every ECU, or a document as an accepted product.

---

# 21. Evidence and source register

## Founder-supplied reference

- XDA Developers, “I built a cheap ESP32-powered OBD into my car, and it shows me what my dashboard doesn't,” 2026-12-03. https://www.xda-developers.com/added-cheap-obd-into-my-car-and-it-shows-me-what-my-dashboard-doesnt/
- Accessible syndicated copy consulted for extraction: https://khanlist.com/story/i-built-a-cheap-esp32-powered-obd-into-my-car-and-it-shows-ed3e1eba

## Technical candidates for review

- ESP-IDF OBD-II component: https://github.com/lahirunirmalx/esp-obd-ii
- ESP Component Registry entry: https://components.espressif.com/components/lahirunirmalx/esp_obd_ii
- Odographe ESP32 OBD telemetry logger: https://github.com/excieve/odographe
- OCTAVE multi-protocol adapter project: https://github.com/RobDeGeorge/OCTAVE

## Standards and official documentation to obtain/verify

- SAE J1979 / ISO 15031 diagnostic services and parameter definitions.
- ISO 15765-4 CAN diagnostic communication.
- ISO 11898 CAN physical/data-link requirements as applicable.
- ISO 7637-2 road-vehicle electrical transient immunity.
- ISO 16750-2 electrical loads.
- CISPR 25 emissions requirements where applicable.
- MCU, CAN transceiver, regulator, TVS, comparator, sensor and output-driver manufacturer datasheets.

The standards list is a research checklist. Confirm the current edition, applicability, legal access and intended product classification before design claims or compliance testing.

---

# 22. Current project state — truthful baseline

| Area | State |
|---|---|
| Product concept | DOCUMENTED |
| RPM-first / speed-second priority | FOUNDER-DIRECTED |
| Shared modular architecture | PROPOSED |
| OBD-II/CAN optional expansion | PROPOSED |
| XDA reference extraction | DESK RESEARCH RECORDED |
| OBD library adoption | NOT DECIDED |
| MCU selection | NOT DECIDED |
| Signal conditioning design | NOT DESIGNED |
| Power protection design | NOT DESIGNED |
| Output stage | NOT DESIGNED |
| Firmware | NOT STARTED |
| PCB / enclosure | NOT STARTED |
| Bench prototype | NOT BUILT |
| Vehicle compatibility | NOT TESTED |
| Safety / EMC compliance | NOT TESTED |
| Commercial readiness | NOT ESTABLISHED |

**Current authorized activity from this handover:** repository research, requirements definition, interface analysis, architecture proposals, source/license review and bounded bench-test planning. Hardware purchases, PCB fabrication, vehicle installation, production changes and commercial release require their own approvals.

---

# 23. Governing FDG references

- [[README|FDG Knowledge Repository — source-of-truth and collaboration rules]]
- [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS Master Index]]
- [[20_FPJIS_FDG_Project_Intelligence_System/README|FPJIS — project lifecycle and acceptance]]
- [[21_FDG_Multi_Collaborator_Intelligence_System/00_FMCIS_Home/FMCIS-0000 - FMCIS Master Index|FMCIS — collaborator allocation and coordination]]
- [[06_Organizational_Architecture/WORK_PACKAGE_STANDARD|NEX-STD-044 Work Package Standard]]
- [[22_FDG_Audit_Intelligence_System/README|FAIS — independent assurance]]
- [[22_FDG_Audit_Intelligence_System/10_System_and_Software_Audit/FAIS-SSA-1001 - Evidence-First Software Defect Diagnosis and Minimal Repair Protocol|FAIS-SSA-1001 v1.1]]
- [[03_Agentic Framework/FDG_PROJECT_START_SKILLS_SECURITY_GATE_2026-10-25|Mandatory Project-Start Skills and Security Preflight]]

---

**FDG engineering principle:** Measure the signal before designing the interface. Define the load before selecting the output. Verify the vehicle before claiming compatibility. Keep the controller independent of any single ECU, tool, model or supplier. Preserve the evidence so the next collaborator can continue without repeating the work.
