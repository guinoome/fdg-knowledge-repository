---
document_id: FEIS-DCKL-0004
title: Drawing, CAD Part and Permit Sheet Reference
status: Draft (founder-requested)
approval: Not yet reviewed by the founder or by a licensed professional
owner: FDG Ecosystem
created: 2026-12-27
change_policy: Additive only; extends FEIS-DCKL-0000 and FEIS-DCKL-0002
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
---

# FEIS-DCKL-0004 — Drawing, CAD Part and Permit Sheet Reference

> **Purpose.** Show what FEIS can draw with today: FDG's own reference sheets and symbols, 259 free CAD parts, the papers a Philippine permit set needs, the first ten plumbing sheets, and sample models for testing. Sources and licences are in [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0002 - Open Reference Library Register and Licence Rules|FEIS-DCKL-0002]].

**Draft.** The drawings are teaching and starting material. No licensed professional has reviewed them, and none may be used for construction or filing as they are.

## 1. How to open the files

- **Without CAD:** open the `.svg` file in a web browser.
- **With CAD:** open the `.dxf` file with the same name. One unit is one millimetre, at full size.
- **On paper:** the reference sheets are A3. Print at 100% to keep the scale shown in the title strip.

A second program written by FDG read every DXF file and found no fault. The files have not been opened in AutoCAD yet, so the first person to open one should report how it looks.

## 2. FDG reference sheets

FDG drew these with AI help. They are free to use (CC0 1.0).

### Plumbing symbols

47 named blocks and their legend. The names are in §3.

[DXF](Open_Library/fdg-drawings/FDG-REF-01-plumbing-symbols.dxf) · [SVG](Open_Library/fdg-drawings/FDG-REF-01-plumbing-symbols.svg)

![Plumbing symbols](Open_Library/fdg-drawings/FDG-REF-01-plumbing-symbols.svg)

### Septic tank for ten people

Plan, section and numbers for a 4,950 L example with two compartments, the first two-thirds of the volume. It passes the WHO check (3,095 L) and the US check (4,732 L). DOH AO 2019-0047 still has to confirm the size.

[DXF](Open_Library/fdg-drawings/FDG-REF-02-septic-tank.dxf) · [SVG](Open_Library/fdg-drawings/FDG-REF-02-septic-tank.svg)

![Septic tank for ten people](Open_Library/fdg-drawings/FDG-REF-02-septic-tank.svg)

### Leaching trench

Section, spacing and layout from the 2021 rules, with the cases that need a clearance first. The area is taken per bedroom until the Local Health Office confirms it.

[DXF](Open_Library/fdg-drawings/FDG-REF-03-leaching-trench.dxf) · [SVG](Open_Library/fdg-drawings/FDG-REF-03-leaching-trench.svg)

![Leaching trench](Open_Library/fdg-drawings/FDG-REF-03-leaching-trench.svg)

### Water pipe and house sewer in one trench

How a non-metallic house sewer may share a trench with a water pipe: the water pipe rests on a solid shelf, at least 300 mm above the top of the sewer (rules PH-SAN-009 and PH-SAN-010).

[DXF](Open_Library/fdg-drawings/FDG-REF-04-water-and-sewer-trench.dxf) · [SVG](Open_Library/fdg-drawings/FDG-REF-04-water-and-sewer-trench.svg)

![Water pipe and house sewer in one trench](Open_Library/fdg-drawings/FDG-REF-04-water-and-sewer-trench.svg)

### Ground tank, pumps and roof tank

Diagram without scale. Tank inlets sit above the overflow, so dirty water cannot go back into the supply.

[DXF](Open_Library/fdg-drawings/FDG-REF-05-tank-and-pump-diagram.dxf) · [SVG](Open_Library/fdg-drawings/FDG-REF-05-tank-and-pump-diagram.svg)

![Ground tank, pumps and roof tank](Open_Library/fdg-drawings/FDG-REF-05-tank-and-pump-diagram.svg)

### Drainage and vent riser, two floors

Diagram without scale. Every trap has a vent and every stack has a cleanout at its base. The notes give the limits of the 1961 US report for stacks of one or two storeys, and for taller ones.

[DXF](Open_Library/fdg-drawings/FDG-REF-06-drainage-vent-riser.dxf) · [SVG](Open_Library/fdg-drawings/FDG-REF-06-drainage-vent-riser.svg)

![Drainage and vent riser, two floors](Open_Library/fdg-drawings/FDG-REF-06-drainage-vent-riser.svg)

### Sample toilet and bath

Small plan with fixtures, pipes, sizes and tags, drawn with the blocks of this library.

[DXF](Open_Library/fdg-drawings/FDG-REF-07-sample-toilet-and-bath.dxf) · [SVG](Open_Library/fdg-drawings/FDG-REF-07-sample-toilet-and-bath.svg)

![Sample toilet and bath](Open_Library/fdg-drawings/FDG-REF-07-sample-toilet-and-bath.svg)

### Blank sheets

[A1 DXF](Open_Library/fdg-drawings/FDG-SHEET-A1.dxf) · [A1 SVG](Open_Library/fdg-drawings/FDG-SHEET-A1.svg) · [A3 DXF](Open_Library/fdg-drawings/FDG-SHEET-A3.dxf) · [A3 SVG](Open_Library/fdg-drawings/FDG-SHEET-A3.svg)

The building code rules show a model title block as Figure III.2. The copy FDG read leaves that picture out, so compare these sheets with the official figure before filing.

## 3. Symbols

Block names in `FDG-REF-01-plumbing-symbols.dxf`:

| Group | Block and meaning |
|---|---|
| Pipe lines | `P-L-CW` cold water; `P-L-HW` hot water; `P-L-HWR` hot water return; `P-L-SOIL` soil pipe (toilet waste); `P-L-WASTE` waste pipe (no toilet waste); `P-L-VENT` vent pipe; `P-L-STORM` rainwater drain; `P-L-PD` pump discharge |
| Valves | `P-V-GATE` gate valve; `P-V-GLOBE` globe valve; `P-V-BALL` ball valve; `P-V-CHECK` check valve (flow to the right); `P-V-BFLY` butterfly valve; `P-V-ANGLE` angle valve; `P-V-PRV` pressure-reducing valve; `P-V-RELIEF` relief valve; `P-V-FLOAT` float valve; `P-V-SOL` solenoid valve; `P-V-BFP` backflow preventer; `P-V-STRAIN` Y strainer |
| Fittings and devices | `P-F-METER` water meter; `P-F-GAUGE` pressure gauge; `P-F-UNION` union; `P-F-FLEX` flexible connector; `P-F-REDUCE` reducer; `P-F-CAP` cap or plug; `P-F-UP` pipe turning up; `P-F-DOWN` pipe turning down; `P-F-TEEUP` branch going up; `P-F-TEEDN` branch going down; `P-F-BIBB` hose bibb; `P-F-ARREST` water-hammer arrester |
| Equipment | `P-E-PUMP` pump; `P-E-PTANK` pressure tank; `P-E-WH` water heater; `P-E-TANK` water tank |
| Drainage | `P-D-TRAP` P-trap (side view); `P-D-FD` floor drain; `P-D-FCO` floor cleanout; `P-D-WCO` wall cleanout; `P-D-RD` roof drain; `P-D-VTR` vent through roof; `P-D-CB` catch basin; `P-D-MH` manhole; `P-D-GT` grease trap; `P-D-ST` septic tank (first part two-thirds); `P-D-SLOPE` direction and slope of flow |

## 4. The first FEIS plumbing set

Ten sheets for one detached house of one or two storeys, up to 250 m². The list follows [[08_FEIS_Engineering_Intelligence_Systems/02_Construction_Management/FEIS-CM-0903 - Philippine-First AI Engineering Agent Positioning and Build Plan 2026-12-26|FEIS-CM-0903]] §12, with two changes in wording. That plan calls the upper level the first floor; here it is the second floor, the usual Philippine name. Sheet P-402 also shows the septic tank, because many lots have no sewer.

| Sheet | Title | It must show | Formulas |
|---|---|---|---|
| **P-001** | General notes | Legend (use FDG-REF-01); Codes and editions used; Design basis: people, litres per person per day, pressures, storage hours; Assumptions in Filipino and English; Pipe materials and tests; How often the owner must have the septic tank emptied. The tank size assumes every 3 years | PLB-030, PLB-034 |
| **P-101** | Ground floor water supply | Meter, main valve and backflow protection; Cold and hot pipes with sizes and tags; A valve for each branch; Hose bibbs with backflow protection | PLB-006, PLB-010, PLB-012 |
| **P-102** | Second floor water supply | Pipes, sizes, tags and valves; Pressure at the highest and farthest fixture | PLB-012, PLB-020 |
| **P-201** | Ground floor drainage | Soil, waste and vent pipes with sizes, slopes and flow arrows; Cleanouts and floor drains; House sewer to the septic tank or public sewer, with levels | DRN-001, DRN-005, DRN-007 |
| **P-202** | Second floor drainage | Branches, slopes, vents and stack location; Ceiling space needed for falls | DRN-005, DRN-007 |
| **P-301** | Water supply riser | Tank, pump and riser in one view; Levels, sizes and valves; Pressure at each floor | PMP-001, PLB-020 |
| **P-302** | Drainage and vent riser | Every stack, branch and vent with sizes; Vent ends above the roof; Cleanout at the base of each stack; Fixture units on each stack, checked against Table A-7 for one or two storeys (short_stacks in data/stacks-and-vents-1961.json) | DRN-001, DRN-005 |
| **P-401** | Tank and pump room | Ground and roof tank sizes, levels, overflow, drain and vent; Pump duty: flow, head, power, suction check; Roof load of the full tank, checked by the structural engineer | PLB-032, PMP-003, PMP-005 |
| **P-402** | Drain connections and septic tank | House sewer profile with levels; Septic tank plan, section and size; Leaching field or sewer connection, with distances | ONS-001, ONS-002, ONS-003, ONS-005 |
| **P-501** | Schedules | Fixture schedule; Pipe and valve schedule; Pump and tank schedule; Check list: done, failed, not run | — |

Formula IDs refer to [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0003 - Engineering Formula Library|FEIS-DCKL-0003]].

**Stack check for a house.** A stack of one or two storeys is checked against Table A-7 of the 1961 report, kept as `short_stacks` in [stacks-and-vents-1961.json](Open_Library/data/stacks-and-vents-1961.json). Formulas DRN-010 to DRN-014 are for three storeys or more. The plumbing code in force sets the size either way.

## 5. What a building permit set needs, and who signs

From section 302 of the 2004 rules of PD 1096, read from an [unofficial copy](https://legaldex.com/laws/revised-implementing-rules-and-regulations-of-the-national-building-code). Get the official text and the city's own checklist before filing: cities add papers. The rules ask for **five sets**.

**The owner brings:** certified true copy of the title (OCT or TCT); tax declaration; current real property tax receipt; if the applicant is not the registered owner: notarized contract of lease or deed of absolute sale; locational clearance from the zoning office; clearances from other agencies where the project needs them.

| Set | Signed and sealed by | Papers | Section |
|---|---|---|---|
| Survey | Geodetic Engineer | Vicinity or location plan; Lot plan; Relocation survey plan and report; Line and grade; Detailed topographic plan of the site and immediate vicinity | 302.3a, 11 |
| Architectural | Architect (for interior design papers, an interior designer may sign instead) | Vicinity map: within 2 km for commercial, industrial and institutional work, 0.5 km for homes; Site development plan; Perspective; Floor plans, 1:100 or larger; At least four elevations; At least two sections; Reflected ceiling plan, 1:100 or larger; Details, including accessible facilities; Schedule of doors and windows; Schedule of finishes; Fire safety documents | 302.3b, 4 |
| Civil and structural | Civil Engineer | Site development plan; Foundation plans and details, 1:100 or larger; Floor and roof framing plans and details, 1:100 or larger; Details and schedules of structural and civil works; Structural analysis and design, except a single detached one-storey building of 20 m² or less; Boring tests, and load tests if needed, for three storeys and higher. Soil exploration for lower buildings too, where the ground may be hazardous; Seismic analysis | 302.3c, 5 |
| Electrical | Professional Electrical Engineer | Location and site plans; Legend or symbols; General notes or specifications; Electrical layout; Schedule of loads, transformers and generating or UPS units; Design analysis; One-line diagram | 302.3d, 6 |
| Mechanical | Professional Mechanical Engineer | Location plan and key plan; General layout for each floor, 1:100 or larger; Sections, 1:100 or larger; Isometric of gas, fuel and oil systems; Plans of store rooms, fuel tanks, fire doors, fire escape ladders and other protective facilities, 1:100; Duct work details; Machinery foundations, 1:50 or larger; Plans of boilers and pressure vessels above 70 kPa; Computations and plans of elevators and escalators, 1:50; Fire suppression, smoke detector and alarm plans | 302.3e, 7 |
| Sanitary | Sanitary Engineer | Location plan and site plan; Detailed plan and layout, 1:100 or larger; Design analysis and technical specifications; Cost estimates | 302.3f, 8 |
| Plumbing | Master Plumber | Location plan and site plan, 1:2000 or larger; Plumbing plans, layouts and details, 1:50 or larger; Legend and general notes; Isometric drawings of the systems; Design analysis and technical specifications; Cost estimates | 302.3g, 9 |
| Electronics | Electronics Engineer | General layout plans with legends; Single-line diagram; Riser diagram; Isometry of the system; Equipment specifications; Design analysis, as applicable; Cost estimates | 302.3h, 10 |

This is a short form. Section 302 gives more detail for many of these papers: read it before filing.

Machinery of at most 14.9 kW: the signature of a licensed Mechanical Engineer is enough, except for pressure vessels, elevators, escalators, dumbwaiters, central, split or packaged air conditioners, and steam, gas or fuel piping.

FEIS prepares drafts. Only the professional named in the table may sign, and FEIS never adds a name, number, signature or seal.

## 6. CAD parts

259 parts, each as a DXF and an SVG file, plus one combined file for each group. All are CC0 1.0. FDG converted them from an open library and kept their shapes and layers.

| Group | Parts | What is in it | Combined file |
|---|---|---|---|
| Plumbing | 27 | Toilets, bidet, lavatories, sinks, bathtubs, showers, water heaters, water softener | [DXF](Open_Library/cad-blocks/libraries/fdg-blocks-plumbing.dxf) · [SVG](Open_Library/cad-blocks/libraries/fdg-blocks-plumbing.svg) |
| Mechanical and electrical | 8 | Outdoor and wall aircon units, exhaust and ceiling fans, boiler, furnace, radiator, electrical panel | [DXF](Open_Library/cad-blocks/libraries/fdg-blocks-mechanical-electrical.dxf) · [SVG](Open_Library/cad-blocks/libraries/fdg-blocks-mechanical-electrical.svg) |
| Appliances | 29 | Cooktops, ranges, hoods, ovens, refrigerators, washers, dryers, dishwasher, fireplaces and stoves | [DXF](Open_Library/cad-blocks/libraries/fdg-blocks-appliances.dxf) · [SVG](Open_Library/cad-blocks/libraries/fdg-blocks-appliances.svg) |
| Cabinets | 36 | Base, wall, tall, corner and sink cabinets, bathroom vanities | [DXF](Open_Library/cad-blocks/libraries/fdg-blocks-casework.dxf) · [SVG](Open_Library/cad-blocks/libraries/fdg-blocks-casework.svg) |
| Furniture | 18 | Beds, sofas, tables, chairs, desk, storage | [DXF](Open_Library/cad-blocks/libraries/fdg-blocks-furniture.dxf) · [SVG](Open_Library/cad-blocks/libraries/fdg-blocks-furniture.svg) |
| Site | 30 | Cars, motorcycle, bicycle, people, trees, shrubs, rocks | [DXF](Open_Library/cad-blocks/libraries/fdg-blocks-site.dxf) · [SVG](Open_Library/cad-blocks/libraries/fdg-blocks-site.svg) |
| Standard mechanical parts | 111 | Bearings, bolts, nuts, washers, pins, keys, gears | [DXF](Open_Library/cad-blocks/libraries/fdg-blocks-standard-parts.dxf) · [SVG](Open_Library/cad-blocks/libraries/fdg-blocks-standard-parts.svg) |

![Plumbing parts](Open_Library/cad-blocks/libraries/fdg-blocks-plumbing.svg)

The list with sizes, layers and sources is in [cad-blocks-index.json](Open_Library/cad-blocks/cad-blocks-index.json).

**To place one:** in fixtures, equipment, appliances, cabinets and furniture, point 0,0 is the middle of the wall side, and the front faces down the page. Put that point on the finished wall and rotate. Cars, trees and people are centred, or nearly so. Layer `CLEARANCE` shows the space people need: turn it off before printing.

**Take care:** these are common North American sizes. Toilets, washing machines and aircon units sold in the Philippines can differ, and squat pans are not included. Check the maker's sheet before fixing a wall or a drain. Philippine product blocks are the first thing worth adding.

## 7. Sample models and test drawings

The [README](Open_Library/README.md) lists all 24 files with their answer keys. The most useful ones:

| File | Use it to test |
|---|---|
| `water-house.ifc`, with `water-house-isometric.svg` and `water-house-pipe-list.json` | Reading pipes, sizes and fittings from a model. The right answer is 44 pipes and 43.27 m |
| `drainage-house.ifc`, with its isometric and pipe list | Drain takeoff. 45 pipes and 22.89 m. Its vents are short stubs that do not reach the roof, so an agent should notice that |
| `multisplit-house.ifc`, with its isometric and pipe list | Aircon refrigerant and drain lines. 51 pipes and 62.27 m |
| `plan-scan.png` with `plan-truth.json` | Reading a crooked, dirty scan |
| `kitchen-count.dxf` with `kitchen-count.truth.json` | Counting blocks when some are hidden or nested |
| `apartment.dxf` | Reading rooms, dimensions and a schedule |

![Water pipes of the sample house](Open_Library/sample-drawings/water-house-isometric.svg)

They are for testing software. They are not designs to copy.

## 8. US hospital details as a checklist

The US Department of Veterans Affairs publishes standard details as free downloads. FDG keeps the 373 DWG files on the founder's PC. They are not in this repository, because the pages FDG read do not say whether the public may republish them. [The index](Open_Library/data/us-va-standard-details-index.csv) lists all 407 titles with official links, so a drafter can see which details a full set usually has.

| Division | Titles in the index | DWG files found | Official PDF |
|---|---|---|---|
| 00 General symbols | 29 | 0 | not available on 2026-12-26 |
| 01 General requirements | 2 | 2 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division01.pdf) |
| 05 Metals | 3 | 3 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division05.pdf) |
| 06 Wood and plastics | 2 | 0 | not available on 2026-12-26 |
| 07 Thermal and moisture protection | 1 | 1 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division07.pdf) |
| 08 Openings | 7 | 7 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division08.pdf) |
| 10 Specialties | 12 | 12 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division10.pdf) |
| 11 Equipment | 7 | 7 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division11.pdf) |
| 12 Furnishings | 3 | 3 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division12.pdf) |
| 13 Special construction | 6 | 6 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division13.pdf) |
| 14 Conveying equipment | 9 | 9 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division14.pdf) |
| 22 Plumbing | 43 | 36 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division22.pdf) |
| 23 Heating, ventilating and air conditioning | 175 | 171 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division23.pdf) |
| 26 Electrical | 42 | 26 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division26.pdf) |
| 27 Communications | 9 | 9 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division27.pdf) |
| 28 Electronic safety and security | 12 | 12 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division28.pdf) |
| 32 Exterior improvements | 44 | 44 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division32.pdf) |
| 33 Utilities | 1 | 1 | [open](https://www.wbdg.org/FFC/VA/VACAD/vadetails_division33.pdf) |
| Newer than the index | — | 24 | — |

These are American hospital details. Use them to learn what a detail should cover, then draw a new one from Philippine rules and the project's own data.

## 9. What is missing

| Missing | How FEIS can get it |
|---|---|
| Real Philippine standard drawings | A person downloads them from DPWH (links in FEIS-DCKL-0002 §8), and FDG asks about use in a paid product |
| Philippine product sizes: squat pans, local toilets, tanks, pumps, inverter aircon | Makers' data sheets, with permission to redraw |
| Electrical, fire, structural and aircon reference sheets | The same method, one discipline at a time, after plumbing is accepted |
| A real, accepted plumbing set | The first pilot project, with the client's written consent |

## 10. Handover

- **Use now:** as a starting point for drafts and as test material.
- **Next step:** one person opens `FDG-REF-06-drainage-vent-riser.dxf` and `fdg-blocks-plumbing.dxf` in AutoCAD, and a licensed Master Plumber marks up FDG-REF-01 to 07.
- **To change a sheet:** correct the drawing, check it with a second program, view it, then update `library-index.json`.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS Master Index]] → [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0000 - Digital Construction Knowledge Library Architecture|FEIS-DCKL-0000]] → [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0002 - Open Reference Library Register and Licence Rules|FEIS-DCKL-0002]] → this document
