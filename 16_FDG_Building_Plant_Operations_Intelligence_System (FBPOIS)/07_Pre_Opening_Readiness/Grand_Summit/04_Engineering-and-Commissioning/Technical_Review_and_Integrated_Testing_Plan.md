# Grand Summit — Technical Review, Dependencies and Integrated Testing Plan (Rev 0)

Stage 4 output of GS-POM-001 §20.2. Registers: [Utility Readiness](Utility_Readiness_Register.csv) · [MEPF Systems](MEPF_System_Register.csv) · [Commissioning / integrated tests](MEPF_Commissioning_Register.csv).

> Engineering criteria are **not** set here. Every capacity, temperature, ΔT, pressure, flow, load and tolerance must come from the approved design, specification, applicable standard or authority, cited with revision (IG-010), and be reviewed by a competent engineer.

## 1. Dependency chain (what blocks what)

```text
Approved schedule + turnover dates (IG-006/007)        Approved MEPF design + equipment schedules (IG-009/010)
            │                                                         │
Permanent utilities available (UTL-001/002, IG-008) ──► Install/inspection ──► Pre-commissioning ──► Individual tests
            │                                                                                      │
Concealed-works inspection + ceiling hold points (CON-005/006)                       Performance tests (criteria from design)
            │                                                                                      │
Room / area completion (RMS-002, CON-002)             Integrated systems tests (IST-*) ◄── fire alarm, EPSS, BMS, elevators
            │                                                                                      │
            └──────────────► Defects closed + evidence reviewed ──► Acceptance ──► Package release (5 conditions)
                                                     ▲
                    Statutory approvals (WS-11) · Staffing/training (WS-10) · Trials (WS-14)
```

Shared-system rule (brief §6.3): an area is not released because its own construction is complete if the chilled water, domestic water, hot water, electrical/EPSS, elevators, fire systems, STP or engineering coverage serving it are not verified for the package load (GS-WS02-UTL-010).

## 2. Engineering concerns → verification steps

### 2.1 Hot-water supply and return (GS-WS03-MEP-003/004/005, R-003, IG-011/025/026/027)

1. Obtain the latest approved hot-water design, riser diagram, hydraulic calculation and revisions.
2. Confirm the approved supply/return arrangement, including whether the discussed 15-riser × 8-floor layout with a common bottom return header is the design.
3. Compare drawings with the site installation, kitchen by kitchen (Level 4) and riser by riser; record locations as SRC records with photos *and* drawing references.
4. Inspect concealed services before ceilings close (CON-005/006).
5. Let the hydraulic design and competent review decide where return lines, balancing valves and circulation pumps are needed. Do not assume every branch needs a dedicated return.
6. Record the design decision and affected locations in the Decision Log before the arrangement is repeated in other towers (GS-WS03-MEP-006).

### 2.2 Hot-water performance (GS-WS04-TNC-008 → IST-ME-04)

Test plan must define, from the approved design: measurement points (supply, return per riser, return header, remote outlets), operating conditions, instruments and calibration, and acceptance criteria with source. Record supply/return temperature, ΔT, circulation flow, pump operation, riser balancing, dead legs, recovery time and water discharged before hot water arrives at remote outlets. Thermal-hygiene (Legionella) controls follow the applicable standard and competent review.

### 2.3 Low-zone domestic water (GS-WS04-TNC-009 → IST-ME-05)

Confirm zone boundaries and supply sources, verify pumps/controls and operating sequence, test pressure and flow at representative remote and critical outlets, log deficiencies.

### 2.4 Chilled water for initial rooms (GS-WS04-TNC-010 → IST-ME-01/02)

Confirm the Package A room list first (IG-003). Then verify plant readiness, pumps, balancing, differential pressure, water temperature, flow, FCU/AHU performance, room temperature response, BMS monitoring and alarms, against design values.

### 2.5 Elevators (GS-WS03-MEP-007 → IST-VT-01/02, IST-FL-04)

Inventory cars and the cars required per package (IG-031); construction completion, statutory inspection/certification, normal and emergency operation, fire recall, communication, rescue procedure and maintenance support.

### 2.6 Utilities and the holiday period (GS-WS01-CON-012, GS-WS04-TNC-011)

Track the five questions from brief §8.6 as explicit requests: utility availability date for real equipment operation; tests possible before the holidays; tests carrying over; blocking construction/utility dependencies; turnover dates. The holiday period itself needs defining (IG-030).

## 3. Commissioning sequence (per system)

1 approved design/submittal check → 2 installation inspection → 3 pre-commissioning → 4 individual equipment test → 5 functional test → 6 performance verification → 7 integrated test → 8 deficiency correction → 9 retest → 10 commissioning report → 11 O&M documents and training → 12 final acceptance.

A commissioning item is never accepted on a contractor's verbal confirmation. Each test record carries the fields in the [commissioning register](MEPF_Commissioning_Register.csv): procedure, preconditions, instruments/calibration, date, participants, conditions, readings, criteria + source, result (Pass / Fail / Conditional / Not Tested), deficiencies, retest, witness/approval.

## 4. Integrated tests defined (16, all Not Tested)

| Group | Tests |
|---|---|
| Electrical & emergency power | IST-EL-01 utility failure / generator start · IST-EL-02 transfer, restoration, emergency loads, alarms |
| Fire & life safety | IST-FL-01 alarm and interfaces · IST-FL-02 HVAC/smoke control interfaces · IST-FL-04 elevator emergency functions · IST-FL-05 fire pumps |
| Mechanical | IST-ME-01 chillers/pumps · IST-ME-02 CHW to initial rooms · IST-ME-03 cooling towers · IST-ME-04 hot water · IST-ME-05 domestic water incl. low zone · IST-ME-06 failure/alarm sequences |
| BMS | IST-BM-01 monitoring/alarms · IST-BM-02 control sequences/interfaces |
| Elevators | IST-VT-01 normal · IST-VT-02 emergency power, communication, rescue |

Locations, procedures and criteria are "Not Provided" until the design and commissioning plans arrive (IG-010, IG-022).

## 5. System inventory status

The MEPF System Register lists 44 **system-level** rows (mechanical, electrical, plumbing, fire, vertical transport, BMS) from brief §5 WS-03. Individual assets, tags, makes, models and capacities are added only from approved equipment schedules (IG-009), using the operations asset-numbering convention (IG-032) so the same IDs pass into FMIS at handover.
