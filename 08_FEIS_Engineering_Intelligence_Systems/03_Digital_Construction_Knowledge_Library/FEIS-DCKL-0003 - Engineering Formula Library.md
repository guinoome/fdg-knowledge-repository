---
document_id: FEIS-DCKL-0003
title: Engineering Formula Library
status: Draft (founder-requested)
approval: Not yet reviewed by the founder or by a licensed professional
owner: FDG Ecosystem
created: 2026-12-27
change_policy: Additive only; extends FEIS-DCKL-0000 and FEIS-DCKL-0002
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
---

# FEIS-DCKL-0003 — Engineering Formula Library

> **Purpose.** Give FEIS calculators and AI agents one written source for engineering formulas: what each one does, its units, when it must not be used, where it comes from, and a value to test it with. It serves [[10_FDG_CORE_Intelligence/FDG-CORE-STD-002_CALCULATION_ENGINE_STANDARD|FDG-CORE-STD-002]] and [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-006_ENGINEERING_CALCULATION_ENGINE_MODULE_STANDARD|FEIP-STD-006]], which stay in charge of how calculators are built.

**Draft.** No licensed professional has reviewed these formulas. A result from them is not a design until a PRC-licensed professional accepts it.

## 1. How to read it

- The tables below are for people. Software reads the same content from [formulas.json](Open_Library/formulas/formulas.json).
- IDs drop the front part: `PLB-010` means `FEIS-F-PLB-010`.
- `log10` is the base-10 logarithm, `log` is the natural logarithm, and angles are in radians.
- **Stop when** is a hard rule. If it applies, do not use the result as it stands: do what the entry says instead, or give no number and say why.
- **Check value** is one worked answer. *Printed* means the source shows the same value. *Exact* means plain arithmetic or a definition. *Second* means another method gave the same answer.

## 2. How to use a formula

1. Pick it by ID. Read "Use for" and "Stop when" first.
2. Convert every input to the units shown. Mixed units cause the worst mistakes: 100 psi is about 70 m of water, not 100.
3. Run the check value. If the calculator does not give it, stop.
4. Calculate, and save the record in the form of [calculation-record.json](Open_Library/templates/calculation-record.json): inputs, unit, source, result, limit.
5. Repeat the important results by another route. The table in [feis-05-checker.md](Open_Library/ai-instructions/feis-05-checker.md) lists the pairs.
6. Report PASS, FAIL, NOT CHECKED or ASK A PERSON. The licensed professional decides.

Then run the 15 mistakes in [calculator-trap-cases.json](Open_Library/data/calculator-trap-cases.json). They come from defects FDG has already met, some of them recorded in the [[22_FDG_Audit_Intelligence_System/04_Engineering_Audit/FAIS_ENGINEERING_CRITICAL_FINDINGS_2026-09-30|FAIS engineering critical findings]].

## 3. What it covers in the Philippine plan

The ten calculation areas are those of [[08_FEIS_Engineering_Intelligence_Systems/02_Construction_Management/FEIS-CM-0903 - Philippine-First AI Engineering Agent Positioning and Build Plan 2026-12-26|FEIS-CM-0903]] §4.3.

| Area | What is here | What is still missing |
|---|---|---|
| 1. Water demand, tanks, pumps | Method covered: PLB-001 to 006 demand, 010 to 021 pipes and pressure, 030 to 038 storage, 040 to 044 hot water, and PMP-001 to 011 | Fixture-unit and pipe-size tables of the plumbing code in force |
| 2. Septic tank and treatment | First checks: ONS-001 to 006 and 008 | Signed DOH AO 2019-0047. Sizing of treatment units |
| 3. Rain and storm drains | STM-001 to 006, DRN-001 to 004 and 007 | PAGASA rainfall tables. Soakaway sizing |
| 4. Lights and small power | Current, voltage drop, number of lights: ELE-001 to 009 | Electrical code tables: wire, breaker and demand factors. Light levels |
| 5. Fire alarm and extinguishers | Nothing. FIR-001 to 004 cover only water flow and reserve | Fire Code (RA 9514) rules |
| 6. Ways out in an emergency | People, number of exits and exit width from the building code rules: BLD-001, 002 and 005 | Fire Code limits on travel distance and exits |
| 7. Aircon load | Air, moisture, ducts, fans and steady heat through a wall: MEC-001 to 011 | A full load method with sun, people and equipment. Local weather data |
| 8. Small concrete members | Forces, footings and basic bending strength: STR-001 to 015 | Every structural code limit: load factors, strength reduction, shear, steel, cover, earthquake details |
| 9. Typhoon wind | Physics only: STR-016 | The structural code's wind map and factors. Fasteners and roof uplift |
| 10. Earthquake | Nothing | The structural code's method |

So the first release (plumbing for one house) has its methods. It still waits for the code tables, the signed DOH order and PAGASA rainfall. Areas 5 and 10 have not started.

## 4. Checks run

- 178 of 178 stored checks pass in Python. 50 match a value printed in the source, 77 are exact, and 51 match a second method.
- 170 of 170 pass again in a second language with a separate parser. The other 8 belong to four formulas that need a loop: PLB-003, EST-003, SIT-003 and SIT-004.
- Planted mistakes, such as a changed number or a wrong name, were caught.

These checks show that the arithmetic matches the sources. They do not show that a formula is the right one for a certain building. That is the engineer's decision.

## 5. Formulas

### General: water, pressure, units (GEN, 7 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **GEN-001** Water density | `rho = (999.83952 + 16.945176 × T - 7.9870401e-3 × T^2 - 46.170461e-6 × T^3 + 105.56302e-9 × T^4 - 280.54253e-12 × T^5) / (1 + 16.879850e-3 × T)` | T: water temperature, degC | Pumps, NPSH, tank expansion. 0 to 100 degC at normal pressure. | Below 0 or above 100 degC; salt water. | T = 20 → 998.234 kg/m3 (printed) |
| **GEN-002** Water dynamic viscosity | `mu = 2.414e-5 × 10^(247.8 / (T + 273.15 - 140))` | T: water temperature, degC | Reynolds number. Good to about 2.5% from 0 to 370 degC. | Fluids other than water. | T = 20 → 0.001002 Pa.s (printed) |
| **GEN-003** Water vapour pressure over liquid water | `pv = exp(-5.8002206e3 / (T+273.15) + 1.3914993 - 4.8640239e-2 × (T+273.15) + 4.1764768e-5 × (T+273.15)^2 - 1.4452093e-8 × (T+273.15)^3 + 6.5459673 × log(T+273.15)) / 1000` | T: water or air temperature, degC | NPSH and humidity. 0 to 200 degC. | Below 0 degC (use the ice equation). | T = 25 → 3.1697 kPa (printed) |
| **GEN-004** Air pressure at altitude | `pa = 101.325 × (1 - 2.25577e-5 × z)^5.2559` | z: height above sea level, m | NPSH and fan work in high places such as Baguio. | Above 11,000 m. | z = 500 → 95.461 kPa (printed) |
| **GEN-005** Pressure to head of water | `h = 1000 × p / (rho × 9.80665)` | p: gauge pressure, kPa; rho: water density, kg/m3 | Every pump and pressure check. | The unit of p is not known. Never mix psi with metres or feet. | p = 689.476, rho = 1000 → 70.307 m (exact) |
| **GEN-006** Reynolds number | `Re = rho × v × (d / 1000) / mu` | rho: density, kg/m3; v: velocity, m/s; d: inside diameter, mm; mu: dynamic viscosity, Pa.s | Choosing the friction method. Laminar below about 2,300. **Note:** Between 2,300 and 4,000 friction is uncertain: say so. | The density or viscosity is not for the real liquid and temperature. | rho = 998.2, v = 1, d = 50, mu = 0.001002 → 49810.4  (second route) |
| **GEN-007** Straight-line reading between two table rows | `y = y1 + (x - x1) × (y2 - y1) / (x2 - x1)` | x: value wanted, table unit; x1: row below, table unit; y1: result below, table unit; x2: row above, table unit; y2: result above, table unit | Demand curve and other smooth tables. | Outside the table, or where a code says to use the next row up. | x = 15, x1 = 10, y1 = 100, x2 = 20, y2 = 200 → 150 table unit (exact) |

### Water supply (PLB, 31 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **PLB-001** Chance that one fixture is running | `p = t / T` | t: length of one use, s; T: time between uses at the busiest time, s | First step of Hunter's method. | T is a guess with no survey behind it. | t = 9, T = 300 → 0.03  (printed) |
| **PLB-002** Chance that exactly r of n fixtures run together | `P = comb(n, r) × p^r × (1 - p)^(n - r)` | n: number of fixtures, no unit; r: number running, no unit; p: chance for one fixture, no unit | Second step of Hunter's method. | Fixtures are used on a timetable (schools at recess, factories at shift change). Then use a schedule, not chance. | n = 6, r = 2, p = 0.03 → 0.0119  (printed) |
| **PLB-003** Number of fixtures to design for | `m = min(k for k in range(n + 1) if 1 - sum(comb(n, r) × p^r × (1 - p)^(n - r) for r in range(k + 1)) <= 0.01)` | n: number of fixtures, no unit; p: chance for one fixture, no unit | Smallest m that is exceeded no more than 1% of the busiest time. | Same as FEIS-F-PLB-002. | n = 16, p = 0.03 → 3 fixtures (printed) |
| **PLB-004** Peak flow from the design number | `Q = m × q` | m: design number, fixtures; q: flow of one fixture, L/s | One kind of fixture only. | Mixed fixtures: use fixture units and the demand curve. | m = 3, q = 1.70344 → 5.11031 L/s (printed) |
| **PLB-005** Fixture units for hot or cold water alone | `W1 = 0.75 × W` | W: listed weight of a fixture with both hot and cold supply, units | Sizing the hot main and the cold main separately. | Fixtures with one supply only: use the full weight. | W = 2 → 1.5 units (printed) |
| **PLB-006** Total building demand | `Qt = Qf + Qc` | Qf: fixture demand from the curve, L/s; Qc: continuous uses such as hose, cooling or pool make-up, L/s | Always add continuous uses after the curve, never before it. | Continuous uses were not asked about. | Qf = 15.5833, Qc = 14.1953 → 29.7786 L/s (printed) |
| **PLB-010** Water velocity in a pipe | `v = 4 × (Q / 1000) / (π × (d / 1000)^2)` | Q: flow, L/s; d: actual inside diameter, mm | Noise, wear and water-hammer checks. The limit comes from the project code or pipe maker. | Only the nominal size is known. Ask for the inside diameter. | Q = 0.630902, d = 26.6446 → 1.13149 m/s (second route) |
| **PLB-011** Smallest inside diameter for a velocity limit | `d = 1000 × √(4 × (Q / 1000) / (π × v))` | Q: flow, L/s; v: velocity limit, m/s | First trial size. Then check pressure. | Used as the final size without the pressure check. | Q = 0.5, v = 1.5 → 20.601 mm (second route) |
| **PLB-012** Pipe friction, Hazen-Williams | `hf = 10.667 × L × (Q / 1000)^1.852 / (C^1.852 × (d / 1000)^4.871)` | L: pipe length plus fitting allowance, m; Q: flow, L/s; C: roughness coefficient, no unit; d: actual inside diameter, mm | Water near room temperature, turbulent flow, pipes of 50 mm and larger; common for smaller pipe with care. | Hot water, other liquids, or laminar flow: use FEIS-F-PLB-013. | L = 100, Q = 2, C = 140, d = 50 → 2.46735 m (second route) |
| **PLB-013** Pipe friction, Darcy-Weisbach | `hf = fr × (L / (d / 1000)) × v^2 / (2 × 9.80665)` | fr: friction factor, no unit; L: pipe length, m; d: actual inside diameter, mm; v: velocity, m/s | Any liquid, any temperature. The more exact method. | The friction factor was guessed. | fr = 0.02, L = 100, d = 50, v = 1 → 2.03998 m (second route) |
| **PLB-014** Friction factor, Swamee-Jain (direct) | `fr = 0.25 / log10((e / d) / 3.7 + 5.74 / Re^0.9)^2` | e: roughness height, mm; d: inside diameter, mm; Re: Reynolds number, no unit | Turbulent flow, Re from 5,000 to 100 million. No repeated trials needed. | Re below 4,000. | e = 0.0001, d = 1, Re = 100000 → 0.0184524  (printed) |
| **PLB-015** Friction factor, Colebrook (one improvement step) | `fr2 = 1 / (-2 × log10((e / d) / 3.7 + 2.51 / (Re × √(fr1))))^2` | e: roughness height, mm; d: inside diameter, mm; Re: Reynolds number, no unit; fr1: previous value; start with FEIS-F-PLB-014, no unit | Repeat until the change is under 0.0001. | Re below 4,000. | e = 0.0001, d = 1, Re = 100000, fr1 = 0.0185139 → 0.0185139  (printed) |
| **PLB-016** Friction factor, laminar flow | `fr = 64 / Re` | Re: Reynolds number, no unit | Re below 2,300. | Turbulent flow. | Re = 1600 → 0.04  (exact) |
| **PLB-017** Loss through a fitting | `hm = K × v^2 / (2 × 9.80665)` | K: loss coefficient, no unit; v: velocity, m/s | Valves, bends, tees, entrances. Published K values are in the data file. | Maker's data exist: use them. | K = 0.9, v = 2 → 0.183549 m (exact) |
| **PLB-018** Fitting loss as extra pipe length | `Le = K × (d / 1000) / fr` | K: loss coefficient, no unit; d: inside diameter, mm; fr: friction factor, no unit | Adding fittings to the pipe length. | Friction factor not known. | K = 1.5, d = 1000, fr = 0.033 → 45.4 m (printed) |
| **PLB-020** Pressure left at the far fixture | `p2 = p1 - rho × 9.80665 × (z2 - z1) / 1000 - rho × 9.80665 × h / 1000 - dpm` | p1: lowest measured supply pressure, kPa; rho: water density, kg/m3; z1: level of the supply point, m; z2: level of the fixture, m; h: pipe and fitting loss, m; dpm: meter, filter and backflow device loss, kPa | The main pass or fail check for a water system. **Note:** Zero is a value: calculate with it. If p2 is negative, the answer is FAIL: say how much head is missing. If p2 is under the fixture's need, the answer is FAIL, whatever the size table says. | p1 is missing: ask, never fill in a default. | p1 = 300, rho = 1000, z1 = 0, z2 = 6, h = 5, dpm = 40 → 152.127 kPa (second route) |
| **PLB-021** Friction allowed per 100 m of pipe | `s = 100 × (ha - hs - hr - hd) / Le` | ha: supply head, m; hs: height to the fixture, m; hr: head the fixture needs, m; hd: meter and device loss, m; Le: pipe length with fittings, m | Choosing pipe sizes along the worst route. | The result is zero or negative: no pipe size works. Say so and offer a tank or pump. | ha = 30, hs = 8, hr = 10.5, hd = 4, Le = 60 → 12.5 m per 100 m (exact) |
| **PLB-030** Average day demand | `Qd = N × q / 1000` | N: people served, persons; q: use per person, L/person/day | Tank, pump and service sizing. | Population is a guess: show the range. | N = 500, q = 100 → 50 m3/day (exact) |
| **PLB-031** Supply needed after leakage | `Qs = Qd / (1 - w)` | Qd: average day demand, m3/day; w: share lost as non-revenue water, e.g. 0.15, no unit | New system 15%, rising to 20% in ten years in the manual cited. | w is 1 or more. | Qd = 261, w = 0.15 → 307 m3/day (printed) |
| **PLB-032** Pump flow for a set number of hours | `Q = Qday × 1000 / (hours × 3600)` | Qday: volume to pump on the busiest day, m3/day; hours: pump running hours, h | Well and transfer pumps. | Running hours not agreed with the owner. | Qday = 400, hours = 18 → 6.17 L/s (printed) |
| **PLB-033** Balancing storage | `V = k × Qd` | k: share of a day's use kept in the tank; 0.25 is the manual's minimum, no unit; Qd: average day demand, m3/day | Elevated or ground tank with a steady supply. | Supply is only part of the day: use FEIS-F-PLB-034. | k = 0.25, Qd = 43.44 → 10.86 m3 (printed) |
| **PLB-034** Storage to ride through a supply break | `V = Qd × hours / 24` | Qd: average day demand, m3/day; hours: longest break in supply, h | Areas with rationed water, common in the Philippines. | Peak use falls inside the break: use hourly figures. | Qd = 12, hours = 16 → 8 m3 (exact) |
| **PLB-035** Water delivered by a pressure tank per cycle | `Vd = Vt × (pc + 101.325) × (1 / (pon + 101.325) - 1 / (poff + 101.325))` | Vt: total tank volume, L; pc: air charge with the tank empty, gauge, kPa; pon: pump starts, gauge, kPa; poff: pump stops, gauge, kPa | Bladder or diaphragm tanks. | pc is above pon: the tank empties before the pump starts. | Vt = 300, pc = 140, pon = 140, poff = 280 → 110.142 L (exact) |
| **PLB-036** Tank volume between pump start and stop | `V = Q × Tc × 60 / 4` | Q: pump flow, L/s; Tc: shortest time allowed between starts, min | One fixed-speed pump. Worst case is when use is half the pump flow. | Maker's limit on starts per hour not known. | Q = 2, Tc = 6 → 180 L (second route) |
| **PLB-037** Pressure wave speed in a pipe | `a = √(Kw × 1e9 / rho) / √(1 + (Kw × d) / (E × e))` | Kw: bulk modulus of water, about 2.2, GPa; rho: water density, kg/m3; d: inside diameter, mm; E: pipe stiffness, GPa; e: wall thickness, mm | Water hammer. | Air in the pipe: the wave is much slower. | Kw = 2.2, rho = 998.2, d = 100, E = 1e+12, e = 5 → 1482 m/s (second route) |
| **PLB-038** Water-hammer pressure rise | `dp = rho × a × dv / 1000` | rho: water density, kg/m3; a: wave speed, m/s; dv: velocity stopped suddenly, m/s | Largest rise from a quick-closing valve in a simple pipe. **Note:** A valve that closes slower than 2L/a gives a smaller rise; L is the length of the pipe. | Pump trips, branches and dead ends: they need a surge study. | rho = 1000, a = 1200, dv = 1 → 1200 kPa (exact) |
| **PLB-040** Heater power | `P = V × (rho / 1000) × 4.186 × (Th - Tc) / (3600 × t)` | V: water heated, L; rho: water density, kg/m3; Tc: cold water, degC; Th: hot water, degC; t: recovery time, h | Storage and instant heaters, before efficiency. | The delivery temperature is not agreed. Hot water scalds: agree the setting and a mixing valve with the licensed designer. | V = 2271.25, rho = 999, Tc = 15.5556, Th = 26.6667, t = 1 → 29.3071 kW (second route) |
| **PLB-041** Share of hot water in a mix | `x = (Tm - Tc) / (Th - Tc)` | Tm: mixed water, degC; Tc: cold water, degC; Th: hot water, degC | Hot-water demand at showers and basins. | Tm is not between Tc and Th. | Tm = 40, Tc = 26, Th = 60 → 0.411765  (exact) |
| **PLB-042** Hot-water return flow | `Q = H / ((rho / 1000) × 4.186 × dT)` | H: heat lost by the pipe loop, kW; rho: water density, kg/m3; dT: allowed drop round the loop, degC | Return pump sizing. | Heat loss was not worked out for the real pipe and insulation. | H = 1, rho = 983.2, dT = 5 → 0.0485947 L/s (exact) |
| **PLB-043** Pipe growth when heated | `dL = alpha × 1e-6 × (L × 1000) × dT` | alpha: expansion coefficient; annealed copper 17, 10^-6/degC; L: length, m; dT: temperature change, degC | Loops, guides and anchors. | Plastic pipe without the maker's coefficient. | alpha = 17, L = 30, dT = 40 → 20.4 mm (exact) |
| **PLB-044** Water growth when heated | `dV = V × (rho1 / rho2 - 1)` | V: water in the closed system, L; rho1: density cold, kg/m3; rho2: density hot, kg/m3 | First step only for an expansion tank in a closed hot-water system. The tank must be larger than this. | Relief valve or check valve not shown on the drawing. | V = 200, rho1 = 998.2, rho2 = 983.2 → 3.051 L (exact) |

### Pumps (PMP, 11 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **PMP-001** Total pump head | `H = hs + hf + hm + hr` | hs: height from lowest water level to delivery point, m; hf: pipe friction, suction and discharge, m; hm: fitting and device losses not already in hf, m; hr: pressure needed at the end, as head, m | Every pump. | Any part given in psi or kPa. Convert first. | hs = 9, hf = 17.4, hm = 0, hr = 6 → 32.4 m (printed) |
| **PMP-002** Water power | `Pw = rho × 9.80665 × (Q / 1000) × H / 1000` | rho: density, kg/m3; Q: flow, L/s; H: total head, m | Lowest power that could do the job. | H is in psi. | rho = 1000, Q = 2, H = 32.4 → 0.635471 kW (printed) |
| **PMP-003** Shaft power | `Pb = rho × 9.80665 × (Q / 1000) × H / (1000 × eta)` | rho: density, kg/m3; Q: flow, L/s; H: total head, m; eta: pump efficiency from the maker's curve, no unit | Motor choice. | Efficiency is not from a real pump curve. Never put pressure in psi where head belongs. | rho = 1000, Q = 31.5451, H = 70.307, eta = 0.8 → 27.187 kW (second route) |
| **PMP-004** Electric input power | `Pe = Pb / etam` | Pb: shaft power, kW; etam: motor efficiency, no unit | Cable, breaker and running cost. | Motor will run above its rated load. | Pb = 1.27, etam = 0.8 → 1.5875 kW (exact) |
| **PMP-005** Suction head available (NPSHa) | `NPSHa = 1000 × (pa - pv) / (rho × 9.80665) + zs - hfs` | pa: air pressure on the water surface, kPa; pv: vapour pressure of the water, kPa; rho: density, kg/m3; zs: water level above pump centre; negative if below, m; hfs: suction pipe loss, m | Cavitation check. Must stay above the maker's NPSHr with a margin. | The maker's NPSHr is missing: report NOT CHECKED, never PASS. | pa = 101.325, pv = 2.339, rho = 998.2, zs = 0, hfs = 0 → 10.11 m (second route) |
| **PMP-006** New flow after a speed change | `Q2 = Q1 × (n2 / n1)` | Q1: flow at speed 1, L/s; n1: speed 1, rpm; n2: speed 2, rpm | Variable-speed pumps, same impeller. | The system has fixed height to lift: read the new point from the curves. | Q1 = 10, n1 = 1750, n2 = 1400 → 8 L/s (exact) |
| **PMP-007** New head after a speed change | `H2 = H1 × (n2 / n1)^2` | H1: head at speed 1, m; n1: speed 1, rpm; n2: speed 2, rpm | As FEIS-F-PMP-006. | As FEIS-F-PMP-006. | H1 = 50, n1 = 1750, n2 = 1400 → 32 m (exact) |
| **PMP-008** New power after a speed change | `P2 = P1 × (n2 / n1)^3` | P1: power at speed 1, kW; n1: speed 1, rpm; n2: speed 2, rpm | Energy saving estimate. | Large fixed height: savings are smaller. | P1 = 10, n1 = 1750, n2 = 1400 → 5.12 kW (exact) |
| **PMP-009** Rough pump curve from one point | `H = H0 × (4 - (Q / Q0)^2) / 3` | H0: head at the duty point, m; Q0: flow at the duty point, L/s; Q: other flow, L/s | Early study only: shut-off head 133% of duty head, no head at twice the duty flow. | Buying a pump. Use the maker's curve. | H0 = 30, Q0 = 5, Q = 0 → 40 m (exact) |
| **PMP-010** Where the rough pump curve meets the pipe system | `Q = √((4 × H0 / 3 - hs) / (H0 / (3 × Q0^2) + k))` | H0: duty head, m; Q0: duty flow, L/s; hs: height to lift, m; k: system loss factor = loss / flow squared, m/(L/s)2 | Early study of what the pump will really deliver. | 4H0/3 is not above hs: the pump cannot lift the water. | H0 = 30, Q0 = 5, hs = 12, k = 0.72 → 5 L/s (exact) |
| **PMP-011** Yearly pumping energy | `E = Pe × hours × days` | Pe: electric input, kW; hours: running hours, h/day; days: days used, days/yr | Running cost: multiply by the price on the client's bill. | Tariff is assumed and not shown. | Pe = 1.5, hours = 6, days = 365 → 3285 kWh/yr (exact) |

### Drainage and vents (DRN, 12 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **DRN-001** Full pipe flow, Manning | `Q = 1000 × (1 / n) × (π × (d / 1000)^2 / 4) × ((d / 1000) / 4)^(2 / 3) × √(S)` | n: roughness, e.g. 0.013, no unit; d: inside diameter, mm; S: slope, m/m | Gravity drains and sewers. | Pipe under pressure. | n = 0.013, d = 100, S = 0.02 → 7.32021 L/s (second route) |
| **DRN-002** Full pipe velocity, Manning | `V = (1 / n) × ((d / 1000) / 4)^(2 / 3) × √(S)` | n: roughness, no unit; d: inside diameter, mm; S: slope, m/m | Self-cleaning check. The lowest velocity allowed comes from the project code. | The pipe runs part full: multiply by FEIS-F-DRN-007. | n = 0.013, d = 100, S = 0.02 → 0.930104 m/s (second route) |
| **DRN-003** Water angle in a part-full pipe | `theta = 2 × acos(1 - 2 × y)` | y: depth of water divided by diameter, no unit | First step for part-full pipes. | y is not between 0 and 1. | y = 0.5 → 3.14159 rad (exact) |
| **DRN-004** Part-full flow as a share of full flow | `ratio = ((theta - sin(theta)) / (2 × π)) × ((theta - sin(theta)) / theta)^(2 / 3)` | theta: from FEIS-F-DRN-003, rad | Drains designed to run part full. | Used above 94% depth, where flow is unstable. | theta = 3.14159 → 0.5  (exact) |
| **DRN-005** Fall along a drain | `dz = L × 1000 × s / 100` | L: length, m; s: slope, % | Invert levels. | The result needs more depth than the site has. | L = 12, s = 2 → 240 mm (exact) |
| **DRN-006** Slope from inches per foot | `s = 100 × i / 12` | i: slope, in/ft | Reading older or US drawings. | The figure is already a percentage or a ratio such as 1:50: do not convert it again. | i = 0.25 → 2.08333 % (exact) |
| **DRN-007** Part-full speed as a share of full speed | `ratio = ((theta - sin(theta)) / theta)^(2 / 3)` | theta: from FEIS-F-DRN-003, rad | Self-cleaning check of a drain that runs part full: multiply the speed from FEIS-F-DRN-002 by it. **Note:** Example: 100 mm pipe at 2%, n = 0.013: 0.93 m/s when full, 0.65 m/s at one-quarter depth. | The depth of the flow is not known. | theta = 3.14159 → 1  (exact) |
| **DRN-010** Flow a drainage stack can carry | `Q = 3.1461e-4 × r^(5 / 3) × d^(8 / 3)` | r: share of the pipe filled by water, 1/4 to 1/3 at most, no unit; d: inside diameter, mm | Stacks of three storeys or more, where the water reaches its top speed. | The building has one or two storeys: use Table A-7 of the report (data file stacks-and-vents-1961.json). r above 1/3. Offsets and the base of the stack need their own check. The code in force still sets the size. | r = 0.291667, d = 76.2 → 4.21443 L/s (printed) |
| **DRN-011** Terminal velocity in a stack | `Vt = 3.0 × 0.3048 × ((Q / 0.0630902) / (d / 25.4))^(2 / 5)` | Q: water flow, L/s; d: inside diameter, mm | Shows why tall stacks do not need velocity breaks. | Short stacks: the water has not reached this speed. | Q = 4.21443, d = 76.2 → 3.16849 m/s (second route) |
| **DRN-012** Fall needed to reach terminal velocity | `Lt = 0.052 × (Vt / 0.3048)^2 × 0.3048` | Vt: terminal velocity, m/s | About one storey for common sizes. | The stack bends, or another branch enters, within that length. | Vt = 3.048 → 1.58496 m (exact) |
| **DRN-013** Air drawn down a stack | `Qa = 27.8 × 0.0630902 × r^(2 / 3) × (1 - r) × (d / 25.4)^(8 / 3)` | r: share of the pipe filled by water, no unit; d: inside diameter, mm | Vent sizing. This is the design value used for the report's vent table (equation 56 less one-third). | The building has one or two storeys. Sewer gas pressure or a surcharged sewer. | r = 0.25, d = 76.2 → 9.77898 L/s (printed) |
| **DRN-014** Longest vent for 25 mm of water pressure | `Lv = 0.3048 × 2200 × (dv / 25.4)^5 / (fr × (Qa / 0.0630902)^2)` | dv: actual inside diameter of the vent, mm; fr: friction factor; 0.0367, 0.0330, 0.0307, 0.0286 for 3, 4, 5, 6 in stacks, no unit; Qa: air flow from FEIS-F-DRN-013, L/s | Vent stack size against length, with fittings counted as length. **Note:** Take off the entrance length of Table 15 (same data file). Example: 3 in vent on a 4 in stack, 165 - 12 = 153 ft (46.6 m). | The building has one or two storeys. Water can enter the vent, or the permit code gives a shorter length: the code wins. | dv = 52.5018, fr = 0.0367, Qa = 9.77898 → 28.6512 m (printed) |

### Rain and storm drainage (STM, 6 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **STM-001** Roof or yard runoff | `Q = C × i × A / 3600` | C: runoff share: 1.0 for roofs, no unit; i: rain intensity for the place and return period, mm/h; A: area seen from above, m2 | Gutters, downspouts, yard drains. | Rain intensity is not from PAGASA or the project code for that place. | C = 1, i = 25.4, A = 0.092903 → 0.000654119 L/s (printed) |
| **STM-002** Half-round level gutter width | `b = 304.8 × 0.0182 × ((i / 25.4) × (A / 0.09290304))^(2 / 5)` | i: rain intensity, mm/h; A: roof area seen from above, m2 | Level half-round gutters with free outfall. | Sloped gutters, blocked outlets, or no freeboard allowed for leaves. | i = 254, A = 36.7896 → 152.223 mm (second route) |
| **STM-003** Rectangular level gutter width | `b = 304.8 × 0.0106 × m^(-4 / 7) × (l / 0.3048)^(3 / 28) × ((i / 25.4) × (A / 0.09290304))^(5 / 14)` | m: gutter depth divided by width, no unit; l: gutter length to the outlet, m; i: rain intensity, mm/h; A: roof area seen from above, m2 | Level box gutters. | Same as FEIS-F-STM-002. | m = 0.75, l = 12, i = 150, A = 80 → 119.701 mm (second route) |
| **STM-004** Rainwater harvest | `V = A × R × Cr / 1000` | A: roof area seen from above, m2; R: rain in the period, mm; Cr: share collected, often 0.8 to 0.9, no unit | Cistern planning by month. | Water is for drinking without treatment. | A = 100, R = 200, Cr = 0.8 → 16 m3 (exact) |
| **STM-005** Time for runoff to arrive | `tc = 0.0195 × L^0.77 × S^(-0.385)` | L: longest water path, m; S: average slope of the path, m/m | Small natural catchments. | Paved city lots: use a local method, with the shortest time allowed by the code. | L = 500, S = 0.02 → 10.5127 min (second route) |
| **STM-006** Rain intensity from a depth table | `i = 60 × P / t` | P: rain depth for the chosen storm, from the PAGASA station table, mm; t: storm length for that depth, min | Turns a PAGASA rainfall depth (RIDF table) into the intensity STM-001 needs. Use a storm length equal to the arrival time from STM-005. | The depth is from another station or an unknown return period; the storm is shorter than 5 minutes. | P = 20, t = 10 → 120 mm/h (exact) |

### Septic tanks, leaching and sewage flow (ONS, 8 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **ONS-001** Daily sewage flow | `Qw = N × q / 1000` | N: users, persons, beds or meals; q: from the 2021 rules table, L per user per day | Septic and leaching design. | The use is not in the table: ask the Local Health Office. A row marked 'drain fields not recommended' (some day schools, hospitals, swimming pools, country clubs): no leaching field. | N = 10, q = 189.5 → 1.89 m3/day (second route) |
| **ONS-002** Septic tank volume, WHO method | `V = N × q + N × n × Fs × S1` | N: users, persons; q: sewage to the tank, L/person/day; n: time between desludging, years; Fs: digestion factor: above 20 degC 1.3 for 1 year, 1.0 for 2 or more, no unit; S1: sludge: 25 toilet only, 40 all wastewater, L/person/year | First check of a tank size. The DOH order governs in the Philippines. | Result under 1,000 L: use at least 1,000 L. Never file a permit on this method alone. | N = 8, q = 180, n = 3, Fs = 1, S1 = 40 → 2400 L (printed) |
| **ONS-003** First compartment | `V1 = 2 × V / 3` | V: total liquid volume, m3 | Two-compartment tank under the 2021 rules. | Using the 1995 rule, which allowed one-half to two-thirds. | V = 3 → 2 m3 (exact) |
| **ONS-004** Tank width for a 2:1 and 1:1 compartment layout | `W = √(V / (3 × d))` | V: total liquid volume, m3; d: liquid depth, 1.2 m or more, m | Compartments 2W and W long, both W wide. | Width under 0.60 m: use 0.60 m and recompute the length. | V = 2.4, d = 1.5 → 0.73 m (printed) |
| **ONS-005** Trench length for a leaching field | `L = max(2, nb) × A / w` | nb: bedrooms served; the formula never goes below 2, bedrooms; A: trench-bottom area from the 2021 rules table, next slower row, m2 per bedroom; w: trench width, 0.45 to 0.90, m | Only the trench bottom counts. Split into lines of 30 m or less. **Note:** Soil faster than 1 minute or slower than 30 minutes needs a clearance first (section 10.5 of the rules). | Percolation is slower than 60 minutes, floods occur, or groundwater or rock is within 1.2 m below: not allowed. UNIT TO CONFIRM: the copy of the 2021 rules says the areas are 'for residences', but not whether per bedroom or per house. The same figures in the 1963 US guide are per bedroom, with at least 2 bedrooms. Keep per bedroom unless the Local Health Office confirms another reading in writing. | nb = 3, A = 17.65, w = 0.6 → 88.25 m (exact) |
| **ONS-006** Retention time, DOH order | `th = max(0.2, 1.5 - 0.3 × log10(N × q))` | N: users, not less than 10, persons; q: sewage per person, L/person/day | Comparison only. | UNVERIFIED COPY. Read from an unofficial, partly garbled copy of DOH AO 2019-0047. Do not design with it until checked against the signed order. | N = 10, q = 189 → 0.517061 days (exact) |
| **ONS-007** Sewer peak factor, Harmon | `PF = 1 + 14 / (4 + √(N / 1000))` | N: people served, persons | Small community sewers. | Fewer than about 1,000 people: use fixture units. | N = 4000 → 3.33333  (exact) |
| **ONS-008** Empty tank floating check | `FS = (Wc + Ws) / (9.80665 × Vs × rho / 1000)` | Wc: weight of the empty tank, kN; Ws: weight of soil held above the tank; below groundwater, use the soil's underwater weight, kN; Vs: tank volume below groundwater, m3; rho: water density, kg/m3 | Any buried tank where groundwater can rise. | Groundwater level not known: assume it reaches the ground. No least factor given by the professional: ASK A PERSON. | Wc = 60, Ws = 10, Vs = 5, rho = 1000 → 1.4276  (exact) |

### Fire water (FIR, 4 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **FIR-001** Flow from one sprinkler | `q = K × √(p / 100)` | K: sprinkler K-factor, L/min/bar^0.5; p: pressure at the sprinkler, kPa | Hydraulic study of sprinkler systems. | Hazard class, spacing and density not fixed by a fire-protection professional. | K = 80.7279, p = 48.2633 → 56.0854 L/min (second route) |
| **FIR-002** Fire water reserve | `V = Q × t / 1000` | Q: sprinkler plus hose flow, L/min; t: time required by the code, min | Tank sizing. Keep it apart from domestic storage. | Flow or time is not taken from the fire code in force. | Q = 1900, t = 60 → 114 m3 (exact) |
| **FIR-003** Flow from a hydrant test | `QR = QF × ((ps - pr) / (ps - pf))^0.54` | QF: measured flow, L/min; ps: static pressure, kPa; pf: pressure while flowing, kPa; pr: pressure wanted, often 138, kPa | What the main can give at a chosen pressure. | Pressure drop in the test was under 10%: test again with more flow. | QF = 3000, ps = 450, pf = 300, pr = 300 → 3000 L/min (exact) |
| **FIR-004** Flow from a pitot reading | `Q = 60000 × c × π × (d / 1000)^2 / 4 × √(2000 × pp / rho)` | c: outlet coefficient, often 0.9, no unit; d: outlet diameter, mm; pp: pitot pressure, kPa; rho: water density, kg/m3 | Hydrant and hose stream tests. | Outlet not running full. | c = 0.9, d = 63.5, pp = 68.9476, rho = 998.2 → 2009.25 L/min (second route) |

### Electrical (ELE, 9 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **ELE-001** Current, single phase | `I = 1000 × P / (V × pf × eta)` | P: output power, kW; V: voltage, V; pf: power factor, no unit; eta: efficiency; 1 for heaters, no unit | Load schedules. | Motor circuits: use the nameplate or the PEC motor table. | P = 2.3, V = 230, pf = 1, eta = 1 → 10 A (exact) |
| **ELE-002** Current, three phase | `I = 1000 × P / (√(3) × V × pf × eta)` | P: output power, kW; V: line voltage, V; pf: power factor, no unit; eta: efficiency, no unit | Load schedules, balanced loads. | Unbalanced phases. | P = 7.5, V = 400, pf = 0.85, eta = 0.88 → 14.4723 A (second route) |
| **ELE-003** Copper wire resistance | `R = 17.241 × (1 + 0.00393 × (T - 20)) / A` | A: conductor area, mm2; T: conductor temperature, degC | Voltage drop and losses, direct current or small wires. | Aluminium; large cables on AC (skin effect). | A = 3.31, T = 20 → 5.21 ohm/km (printed) |
| **ELE-004** Voltage drop, single phase | `dV = 2 × I × (L / 1000) × (R × pf + X × √(1 - pf^2))` | I: current, A; L: one-way length, m; R: resistance at working temperature, ohm/km; X: reactance, ohm/km; pf: power factor, no unit | Feeders and branch circuits. | The limit is not agreed. The project code decides it. | I = 20, L = 30, R = 6.3, X = 0.1, pf = 0.9 → 6.87775 V (second route) |
| **ELE-005** Voltage drop, three phase | `dV = √(3) × I × (L / 1000) × (R × pf + X × √(1 - pf^2))` | I: current, A; L: one-way length, m; R: resistance, ohm/km; X: reactance, ohm/km; pf: power factor, no unit | Feeders, balanced loads. | As FEIS-F-ELE-004. | I = 60, L = 50, R = 1.5, X = 0.09, pf = 0.85 → 6.88835 V (second route) |
| **ELE-006** Resistance of one ground rod | `Rg = rho / (2 × π × L) × (log(8 × L / d) - 1)` | rho: soil resistivity, ohm.m; L: rod length in the ground, m; d: rod diameter, m | First estimate before a field test. | Soil resistivity was not measured. The site test decides, not this sum. | rho = 100, L = 3, d = 0.016 → 33.4997 ohm (second route) |
| **ELE-007** Number of lights, lumen method | `N = ceil(E × A / (lm × UF × MF))` | E: light level wanted, lux; A: floor area, m2; lm: light output of one fixture, lm; UF: utilisation factor from the maker, no unit; MF: maintenance factor, no unit | Even general lighting. | Factors are guessed. | E = 300, A = 48, lm = 3600, UF = 0.6, MF = 0.8 → 9 fixtures (exact) |
| **ELE-008** Capacitor to correct power factor | `Qc = P × (tan(acos(pf1)) - tan(acos(pf2)))` | P: load, kW; pf1: present power factor, no unit; pf2: wanted power factor, no unit | Utility penalty studies. | Harmonics from drives: needs a specialist. | P = 100, pf1 = 0.8, pf2 = 0.95 → 42.1316 kvar (exact) |
| **ELE-009** Short-circuit current at a transformer | `Isc = S / (√(3) × V) × 100 / Z` | S: transformer rating, kVA; V: secondary line voltage, V; Z: impedance, % | Likely fault current at the transformer, three phase, strong supply. The breaking capacity (kA) of the breaker must not be lower than this. | Motors or generators add to the fault, or the fault is far along a cable: needs a full study by the electrical engineer. | S = 500, V = 400, Z = 5 → 14.434 kA (exact) |

### Air conditioning and ventilation (MEC, 11 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **MEC-001** Sensible heat carried by air | `Qs = rho × (q / 1000) × 1.006 × dT` | rho: air density, about 1.2, kg/m3; q: air flow, L/s; dT: temperature difference, degC | Supply air and fresh air loads. | Humid air removed as water: add FEIS-F-MEC-002. | rho = 1.2015, q = 471.947, dT = 11.1111 → 6.33034 kW (second route) |
| **MEC-002** Latent heat carried by air | `Ql = rho × (q / 1000) × 2501 × dW` | rho: air density, kg/m3; q: air flow, L/s; dW: humidity ratio difference, kg/kg | Fresh air in a humid climate: large in the Philippines. | Humidity ratio not worked out from real weather data. | rho = 1.2015, q = 471.947, dW = 0.005 → 7.09232 kW (second route) |
| **MEC-003** Humidity ratio | `W = 0.621945 × RH × pws / (p - RH × pws)` | RH: relative humidity, 0 to 1, no unit; pws: vapour pressure from FEIS-F-GEN-003, kPa; p: air pressure, kPa | Cooling load and condensation. | RH typed as a percent. | RH = 1, pws = 3.1697, p = 101.325 → 0.0200843 kg/kg (exact) |
| **MEC-004** Heat content of moist air | `h = 1.006 × T + W × (2501 + 1.86 × T)` | T: dry-bulb temperature, degC; W: humidity ratio, kg/kg | Cooling coil load. | Below 0 degC, or W read from a chart made for another altitude. | T = 30, W = 0.02 → 81.316 kJ/kg (printed) |
| **MEC-005** Volume of moist air | `v = 0.287042 × (T + 273.15) × (1 + 1.607858 × W) / p` | T: dry-bulb temperature, degC; W: humidity ratio, kg/kg; p: air pressure, kPa | Air density for fans and ducts. | The pressure is a gauge reading. Use absolute air pressure. | T = 30, W = 0.02, p = 95.461 → 0.940855 m3/kg (printed) |
| **MEC-006** Round duct equal to a rectangular duct | `De = 1.30 × (a × b)^0.625 / (a + b)^0.25` | a: one side, mm; b: other side, mm | Same flow and same friction. | Side ratio above 4: poor duct. | a = 300, b = 300 → 327.9 mm (exact) |
| **MEC-007** Velocity pressure in a duct | `pv = rho × v^2 / 2` | rho: air density, kg/m3; v: air velocity, m/s | Duct fitting losses and pitot readings. | Air faster than about 100 m/s, where it starts to compress. | rho = 1.2015, v = 20.3454 → 249.089 Pa (second route) |
| **MEC-008** Fan or duct flow from air changes | `q = ACH × V / 3.6` | ACH: air changes per hour, 1/h; V: room volume, m3 | Toilets, kitchens, pump rooms. | Fumes, gas or combustion air: needs its own calculation. | ACH = 10, V = 36 → 100 L/s (exact) |
| **MEC-009** Fan shaft power | `P = (q / 1000) × dp / (1000 × eta)` | q: air flow, L/s; dp: total pressure rise, Pa; eta: fan efficiency, no unit | Motor choice. | Efficiency is guessed. | q = 471.947, dp = 249.089, eta = 1 → 0.117322 kW (second route) |
| **MEC-010** Heat through a wall or roof | `Q = A × dT / Rt` | A: area, m2; dT: temperature difference; use a sun-adjusted value for roofs, degC; Rt: sum of all layer resistances and air films, m2.degC/W | Cooling load, steady state. | Sun on the roof was ignored. | A = 20, dT = 8, Rt = 0.4 → 400 W (exact) |
| **MEC-011** Chilled water flow | `q = Qc / ((rho / 1000) × 4.186 × dT)` | Qc: cooling load, kW; rho: water density, kg/m3; dT: water temperature rise, degC | Chiller and coil piping. | The load did not come from a cooling-load calculation, or the loop carries glycol, which holds less heat. | Qc = 35.1685, rho = 999.7, dT = 5.55556 → 1.51416 L/s (second route) |

### Structures: first checks only (STR, 16 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **STR-001** Simple beam, even load: moment | `M = w × L^2 / 8` | w: load, kN/m; L: span, m | First check of slab strips, lintels and pipe supports. | Any permit design. A civil or structural engineer must design and sign. | w = 10, L = 6 → 45 kN.m (second route) |
| **STR-002** Simple beam, even load: sag | `y = 5 × w × (L × 1000)^4 / (384 × E × 1000 × I × 1e6)` | w: load, kN/m; L: span, m; E: stiffness, GPa; I: second moment of area, 10^6 mm4 | Serviceability look. | Cracked concrete or long-term load. | w = 10, L = 6, E = 200, I = 50 → 16.875 mm (second route) |
| **STR-003** Simple beam, load at the middle: moment | `M = P × L / 4` | P: load, kN; L: span, m | Beams carrying one load in the middle, such as a pipe hanger. | Never for lifting: a lifting engineer must add impact and safety factors. Otherwise as FEIS-F-STR-001. | P = 20, L = 4 → 20 kN.m (exact) |
| **STR-004** Simple beam, load at the middle: sag | `y = P × 1000 × (L × 1000)^3 / (48 × E × 1000 × I × 1e6)` | P: load, kN; L: span, m; E: stiffness, GPa; I: second moment of area, 10^6 mm4 | As FEIS-F-STR-002. | As FEIS-F-STR-002. | P = 20, L = 4, E = 200, I = 50 → 2.66667 mm (second route) |
| **STR-005** Cantilever, even load: moment | `M = w × L^2 / 2` | w: load, kN/m; L: length, m | Canopies, brackets. | As FEIS-F-STR-001. | w = 5, L = 2 → 10 kN.m (exact) |
| **STR-006** Cantilever, load at the end: sag | `y = P × 1000 × (L × 1000)^3 / (3 × E × 1000 × I × 1e6)` | P: load, kN; L: length, m; E: stiffness, GPa; I: second moment of area, 10^6 mm4 | Brackets and pipe supports. | As FEIS-F-STR-002. | P = 5, L = 1.5, E = 200, I = 10 → 2.8125 mm (second route) |
| **STR-007** Rectangle: second moment of area | `I = b × h^3 / 12 / 1e6` | b: width, mm; h: depth, mm | Section properties. | Cracked concrete: the real value is smaller. Hollow or built-up shapes need their parts added or taken away. | b = 200, h = 300 → 450 10^6 mm4 (second route) |
| **STR-008** Soil pressure under a footing | `q = P / (B × L) + 6 × M / (B × L^2)` | P: column load with footing weight, kN; M: moment along L, kN.m; B: width, m; L: length in the direction of the moment, m | Largest pressure when M/P is not above L/6. | M/P above L/6: use FEIS-F-STR-009. Allowable soil pressure must come from a soil report. | P = 200, M = 20, B = 1.5, L = 1.5 → 124.444 kPa (second route) |
| **STR-009** Soil pressure when part of the footing lifts | `q = 2 × P / (3 × B × (L / 2 - M / P))` | P: load, kN; M: moment, kN.m; B: width, m; L: length, m | M/P between L/6 and L/2. | M/P at or above L/2: the footing overturns. | P = 200, M = 50, B = 1.5, L = 1.5 → 177.778 kPa (exact) |
| **STR-010** Active earth pressure factor | `Ka = tan(radians(45 - phi / 2))^2` | phi: soil friction angle, deg | Yielding walls, level backfill, drained soil. | Basement and tank walls that cannot move need the higher at-rest value. | phi = 30 → 0.333333  (exact) |
| **STR-011** Earth push on a wall | `Pa = 0.5 × Ka × g × H^2` | Ka: pressure factor, no unit; g: soil unit weight, kN/m3; H: height, m | Acts at H/3 above the base. | Groundwater behind the wall: add water pressure. Vehicles, buildings or stored soil near the top: add their push. | Ka = 0.333333, g = 18, H = 3 → 27 kN/m (exact) |
| **STR-012** Water push on a tank wall: base moment | `M = 9.80665 × (rho / 1000) × h^3 / 6` | rho: water density, kg/m3; h: water depth, m | Wall free at the top, fixed at the base. | Walls held on three or four sides: use plate theory. | rho = 1000, h = 2 → 13.0755 kN.m/m (second route) |
| **STR-013** Ring pull in a round tank | `T = 9.80665 × (rho / 1000) × h × D / 2` | rho: water density, kg/m3; h: depth to the ring, m; D: diameter, m | Free-sliding base. | Fixed base; earthquake sloshing. | rho = 1000, h = 3, D = 2 → 29.42 kN/m (exact) |
| **STR-014** Column buckling load | `Pcr = π^2 × E × 1000 × I × 1e6 / (Kc × L × 1000)^2 / 1000` | E: stiffness, GPa; I: smallest second moment of area, 10^6 mm4; Kc: end factor, 1.0 for pinned ends, no unit; L: length, m | Slender steel posts. | Used as the design strength. Code reductions apply. | E = 200, I = 5, Kc = 1, L = 4 → 616.85 kN (second route) |
| **STR-015** Concrete beam: bending strength of a rectangle | `Mn = As × fy × (d - As × fy / (0.85 × fc × b) / 2) / 1e6` | As: tension bar area, mm2; fy: bar yield strength, MPa; fc: concrete strength (cylinder), MPa; b: width, mm; d: depth from the top to the bar centre, mm | First check of a beam or slab strip with bars in tension only. This is the nominal strength, before any strength-reduction factor. | Bars in compression, a flanged beam, or steel that does not reach yield. The structural code (NSCP) sets the reduction factor, least and most steel, shear, cover, spacing and earthquake details: none are here. | As = 1500, fy = 414, fc = 28, b = 300, d = 500 → 283.494 kN.m (second route) |
| **STR-016** Wind push from wind speed (physics only) | `q = 0.5 × rho × V^2 / 1000` | rho: air density, 1.225 at sea level and 15 degC, kg/m3; V: wind speed, m/s | Shows how fast wind load grows: double the speed, four times the push. A sense check on a code calculation. | Used as a design load. The structural code (NSCP) adds the local wind speed map, height, ground roughness, hills, gusts, building shape and openings. | rho = 1.225, V = 1 → 0.0006125 kPa (exact) |

### Quantities and cost (EST, 9 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **EST-001** Weight of reinforcing bar | `w = 7850 × π × (d / 1000)^2 / 4` | d: bar diameter, mm | Rebar lists. Short form: d squared divided by 162. | Lap lengths and waste not added. | d = 16 → 1.58025 kg/m (second route) |
| **EST-002** Concrete hollow blocks per square metre | `n = 1 / (h × l)` | h: block height with joint, m; l: block length with joint, m | Net wall area, openings taken out. | Waste and half blocks not added. | h = 0.2, l = 0.4 → 12.5 pcs/m2 (exact) |
| **EST-003** Concrete order | `V = sum(vols) × (1 + waste)` | vols: list of member volumes, m3; waste: allowance, e.g. 0.05, no unit | Cast-in-place concrete. | Members counted twice at joints. | sum → 4.2 m3 (exact) |
| **EST-004** Cement in one cubic metre of concrete | `C = (1 - air) / (wc / 1000 + 1 / 3150 + fa / rs + ca / rg)` | air: air share, e.g. 0.02, no unit; wc: water to cement ratio by weight, no unit; fa: sand to cement by weight, no unit; ca: gravel to cement by weight, no unit; rs: sand particle density, about 2650, kg/m3; rg: gravel particle density, about 2700, kg/m3 | Material list from a mix design. Divide by the bag weight, 40 kg. | The mix strength was not proven by tests. | air = 0.02, wc = 0.5, fa = 2, ca = 3, rs = 2650, rg = 2700 → 365.224 kg (second route) |
| **EST-005** Earth volume between two sections | `V = L / 6 × (A1 + 4 × Am + A2)` | L: distance, m; A1: first section, m2; Am: middle section, measured or drawn, m2; A2: last section, m2 | Trenches, pits and roads. | The middle section was taken as the average of the ends. | L = 3, A1 = 16, Am = 9, A2 = 4 → 28 m3 (exact) |
| **EST-006** Loose volume to haul | `Vl = Vb × (1 + sw)` | Vb: volume in the ground, m3; sw: swell, e.g. 0.25, no unit | Truck trips. | Swell is a guess for that soil. | Vb = 40, sw = 0.25 → 50 m3 (exact) |
| **EST-007** Pipe lengths to buy | `n = ceil(L × (1 + waste) / Lp)` | L: measured length, m; waste: allowance, no unit; Lp: length of one pipe, e.g. 3 or 6, m | Bill of materials. | Pieces cut on site do not fit the joints. | L = 55, waste = 0.05, Lp = 3 → 20 pcs (exact) |
| **EST-008** Selling price with VAT | `SP = DC × (1 + oh) × (1 + pr) × (1 + vat)` | DC: direct cost: materials, labour, equipment, PHP; oh: overhead, no unit; pr: profit, no unit; vat: value-added tax, no unit | Private quotations. VAT is applied last. | Tax status was not checked with the accountant. Government bids follow the agency's own form. | DC = 100000, oh = 0.1, pr = 0.1, vat = 0.12 → 135520 PHP (exact) |
| **EST-009** Working days for a crew | `D = Qty / (out × crews)` | Qty: quantity, unit; out: output of one crew per day, unit/day; crews: number of crews, no unit | Schedule and labour cost. | Output is not from FDG's own records. | Qty = 120, out = 10, crews = 2 → 6 days (exact) |

### Lot survey (SIT, 4 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **SIT-001** North part of a lot line (latitude) | `dN = D × cos(radians(b))` | D: distance on the title, m; b: angle from north, clockwise 0 to 360, deg | Drawing a lot from a Philippine title. S 45 E is 135 degrees. | The title text is unclear: get the certified copy. | D = 20, b = 135 → -14.1421 m (exact) |
| **SIT-002** East part of a lot line (departure) | `dE = D × sin(radians(b))` | D: distance, m; b: angle from north, clockwise, deg | As FEIS-F-SIT-001. | As FEIS-F-SIT-001. | D = 20, b = 135 → 14.1421 m (exact) |
| **SIT-003** Gap when the lot is closed | `e = hypot(sum(dN), sum(dE))` | dN: list of north parts, m; dE: list of east parts, m | Quality check. Compare with the total boundary length. | The gap is large: do not adjust it away. A geodetic engineer must settle it. | 0.03 and 0.04 give 0.05 → 0.05 m (exact) |
| **SIT-004** Lot area from corner points | `A = abs(sum(x[i] × y[(i + 1) % len(x)] - x[(i + 1) % len(x)] × y[i] for i in range(len(x)))) / 2` | x: list of east positions in order, m; y: list of north positions in order, m | Compare with the area printed on the title. | Lines cross each other, or the area differs from the title. | 20 x 10 m lot → 200 m2 (exact) |

### Rooms and exits (BLD, 5 formulas)

| ID and name | Formula | Where | Use for | Stop when | Check value |
|---|---|---|---|---|---|
| **BLD-001** People to plan for (occupant load) | `N = ceil(A / a)` | A: floor area of the use, m2; a: from the building code table, m2/person | Exits, toilets and ventilation. | Fixed seats: count the seats. | A = 93, a = 9.3 → 10 persons (exact) |
| **BLD-002** Total exit width | `w = (N + 0.5 × N1 + 0.25 × N2) / 165` | N: people of this storey, persons; N1: people of the next storey up, plus the next one down if it goes out through this level, persons; N2: people of the storey beyond that, persons | Keep the largest width all the way out. Find the number of exits with FEIS-F-BLD-005. Smallest door: 0.90 m x 2.00 m. | The Fire Code asks for more: the stricter rule wins. | N = 330, N1 = 0, N2 = 0 → 2 m (exact) |
| **BLD-003** Smallest window area | `Aw = max(0.10 × Af, 1.0)` | Af: floor area of the room, m2 | Habitable rooms with natural light and air. | The window does not open to a court, yard or street. | Af = 8 → 1 m2 (exact) |
| **BLD-004** Room air volume per person | `va = A × H / N` | A: floor area, m2; H: ceiling height, m; N: people, persons | Compare: habitable 14.00, workshop and office 12.00, school 3.00. | The ceiling slopes: use its average height. A result below the least for that use means fewer people. | A = 12, H = 2.7, N = 2 → 16.2 m3/person (exact) |
| **BLD-005** Number of exits | `E = 1 + min(1, max(0, ceil(N) - k)) + min(1, max(0, ceil(N) - 499)) + min(1, max(0, ceil(N) - 999))` | N: people counted as in FEIS-F-BLD-002: this storey + 50% of the next + 25% of the one beyond, persons; k: two exits are needed above this many: 10 on the second floor, 0 on any floor above it and in a basement, otherwise the last column of the people table in ph-building-code-rules-2004.json, persons | Least number of exits of one storey. One to start with, two above k people, three from 500, four from 1,000. Keep the largest number all the way out. **Note:** A basement used only to service the building is not counted as a storey that needs two. | A mezzanine larger than 185 m2 or longer than 18 m: two stairs. The Fire Code asks for more: the stricter rule wins. | N = 525, k = 50 → 3 exits (exact) |

## 6. Main sources

| Source | Used for |
|---|---|
| Hunter, [NBS BMS65](https://nvlpubs.nist.gov/nistpubs/Legacy/BMS/nbsbuildingmaterialsstructures65.pdf) (1940) and [NBS BMS79](https://nvlpubs.nist.gov/nistpubs/Legacy/BMS/nbsbuildingmaterialsstructures79.pdf) (1941) | Water demand and fixture units |
| Wyly and Eaton, [NBS Monograph 31](https://nvlpubs.nist.gov/nistpubs/Legacy/MONO/nbsmonograph31.pdf) (1961) | Drainage stacks and vents |
| Beij, [NBS Research Paper RP644](https://nvlpubs.nist.gov/nistpubs/jres/12/jresv12n2p193_A2b.pdf) (1934) | Roof gutters |
| [NBS Handbook 100](https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf) (1966) | Copper wire |
| [US EPA, EPANET 2.2 manual](https://raw.githubusercontent.com/USEPA/EPANET2.2/master/User_Manual/docs/3_network_model.rst), chapter 3 | Pipe friction, fittings, pump curves |
| [Kestin, Sokolov and Wakeham](https://srd.nist.gov/jpcrdreprint/1.555581.pdf) (1978) | Checks on water density and viscosity |
| [PsychroLib](https://github.com/psychrometrics/psychrolib) and [fluids](https://github.com/CalebBell/fluids), both MIT | Published test values for moist air and friction factors |
| [WHO on-site sanitation guide](https://www.pseau.org/outils/ouvrages/who_guide_on_site_sanitation.pdf) (1992) and [USDA bulletin 274](https://ageconsearch.umn.edu/record/308945) (1963) | Septic tank and trench cross-checks |
| [2021 sanitation rules](https://legaldex.com/laws/revised-implementing-rules-and-regulations-of-chapter-xvii-of-the) and [2004 building code rules](https://legaldex.com/laws/revised-implementing-rules-and-regulations-of-the-national-building-code), unofficial copies | Sewage flow, compartments, people per area, exits, windows, air |
| Rural Water Supply Design Manual, Volume 1 (Philippines, 2012) | Daily demand, leakage, storage |

The other formulas come from basic mechanics, circuit theory, geometry and surveying, worked out by FDG. Source reports from NBS are republished courtesy of the National Institute of Standards and Technology.

## 7. Handover

- **Use now** as reference and as test values for FEIS calculators.
- **Before a calculator ships:** the licensed professional of each discipline accepts its formulas, the code tables are supplied with their edition, and FDG-CORE-STD-002 is met.
- **To change a formula:** change `formulas.json`, run every check in two languages, then update the table here. Never change only one of them.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS Master Index]] → [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0000 - Digital Construction Knowledge Library Architecture|FEIS-DCKL-0000]] → [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0002 - Open Reference Library Register and Licence Rules|FEIS-DCKL-0002]] → this document
