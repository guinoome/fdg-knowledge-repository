# FDG Open Library for FEIS

Drawings, CAD parts, formulas, AI instructions and reference data that FEIS may use freely.

FDG made these files, or took them from open or public-domain sources that are named here. Nothing was copied from a paid product or a paid code book.

**Status: DRAFT, 27 December 2026.** No licensed professional has reviewed this library yet. Do not build, file or sell a design from it until a PRC-licensed professional has checked and signed that design.

## What is inside

| Folder | What you get | Count | Licence |
|---|---|---|---|
| `fdg-drawings` | Plumbing symbols, septic tank, leaching trench, shared trench, tank and pump, drainage riser, sample bathroom, and blank A1 and A3 sheets | 9 sheets, each as DXF and SVG | CC0 1.0, made by FDG with AI help |
| `cad-blocks` | Toilets, sinks, heaters, aircon, appliances, cabinets, furniture, cars, trees, people, bolts and more | 259 parts, each as DXF and SVG, plus 7 combined files | CC0 1.0 |
| `formulas` | Water, pumps, drains, rain, septic, fire water, electrical, aircon, structure, quantities, lot survey, rooms and exits | 133 formulas with 178 checks | CC0 1.0 |
| `data` | Philippine sanitation and building rules, permit papers, water demand, stack and vent tables, test cases | 11 files | Facts with sources. See each file |
| `ai-instructions` | Shared rules and eight FEIS agent roles, from project lead to field runner | 9 files | CC0 1.0 |
| `templates` | Calculation record, project record, review comments, assumption list in Filipino and English | 4 files | CC0 1.0 |
| `open-skills` | Ten open AI skill texts in full, and a list of 304 public skills with links and the licence shown for each | 11 files | Apache 2.0. The list gives each licence |
| `sample-drawings` | Open house models with pipes, drains and aircon, a bad scan and other drawings with answer keys | 24 files | See the table below |
| `source-reports` | Four original US government reports behind the water and drainage formulas | 4 PDFs | Reprinted under the permission of NIST |
| `licenses` | The licence texts that go with the copied files | 6 files | |

`library-index.json` lists every file with its size and checksum.

## Where to start

| You want to | Open |
|---|---|
| See a drawing without CAD | any `.svg` file, in a web browser |
| Use a drawing in CAD | the `.dxf` file with the same name. One unit is one millimetre |
| Get many fixtures at once | `cad-blocks/libraries/fdg-blocks-plumbing.dxf`. Every part is a named block |
| Calculate something | `formulas/formulas.json`, or the readable tables in FEIS-DCKL-0003 |
| Look up a Philippine rule | `data/ph-sanitation-rules-2021.json` or `data/ph-building-code-rules-2004.json` |
| Know which papers and signatures a permit needs | `data/ph-permit-documents-and-sheets.json` |
| Set up an AI agent | `ai-instructions/feis-00-shared-rules.md` first, then the role |
| Test an AI agent or a calculator | `data/calculator-trap-cases.json`, `data/agent-behaviour-tests.json` and the answer keys in `sample-drawings` |

## Check these before real use

1. **The Philippine rules were read from unofficial copies.** The copies have printing slips, and each data file lists the ones we found. Get the official text for a permit.
2. **Leaching field area.** The 2021 rules give the areas "for residences" and do not say if that means per bedroom or per house. A 1963 US guide prints the same figures per bedroom, with two bedrooms as the least. We use per bedroom. Ask the Local Health Office or the DOH to confirm in writing.
3. **Septic tank capacity.** DOH AO 2019-0047 governs. We have only a partly unreadable, unofficial copy. The one formula read from it, FEIS-F-ONS-006, is marked: do not design with it. The tank in FDG-REF-02 is an example that passes two foreign checks.
4. **Code tables are not here.** Fixture units, pipe size tables, wire ampacity and structural limits come from the plumbing, electrical and structural codes. The licensed designer supplies the edition in force.
5. **CAD parts use common North American sizes.** Compare each one with the product sold in the Philippines.
6. **CAD software.** A second program that we wrote read every DXF file made here and found no fault. We have not opened them in AutoCAD yet.

## Sample drawings and their answer keys

| File | What it is | Answer key | From |
|---|---|---|---|
| `water-house.ifc` | House with cold water, hot water and return pipes, 6 fixtures, a tank and a heater | `water-house-pipe-list.json`: 44 pipes, 43.27 m | CivilCraft, Apache 2.0 |
| `drainage-house.ifc` | House with drains and short vent stubs, 6 fixtures | `drainage-house-pipe-list.json`: 45 pipes, 22.89 m | CivilCraft, Apache 2.0 |
| `multisplit-house.ifc` | Aircon with one outdoor and three indoor units, with refrigerant and condensate lines | `multisplit-house-pipe-list.json`: 51 pipes, 62.27 m | CivilCraft, Apache 2.0 |
| `small-house.ifc` | One floor, two rooms, 5 walls, 2 doors, 3 windows | counts in this row | CivilCraft, Apache 2.0 |
| `bimcraft-mep-plant-room.ifc` | Plant room with ducts, pipes, pump, boilers and tank, in 9 systems | none | CivilCraft, Apache 2.0 |
| `kitchen-count.dxf`, `.dwg` | Commercial kitchen in inches, for counting blocks. Some items are hidden or nested on purpose | `kitchen-count.truth.json` | CivilCraft, Apache 2.0 |
| `geometry-measure.dxf`, `.dwg` | Simple shapes in inches, for measuring lengths and areas | none | CivilCraft, Apache 2.0 |
| `plan-clean.png`, `plan-clean-b.png`, `plan-scan.png` | Two-floor house plan as clean pictures, and the ground floor as a crooked, dirty scan | `plan-truth.json` | CivilCraft, Apache 2.0 |
| `apartment.dxf` | One-bedroom apartment with dimensions and a room schedule, in millimetres | rooms of 34.6, 16.4 and 7.7 m² in its schedule | CADCraft contributors, MIT |
| `bsi-Building-Architecture.ifc`, `bsi-Building-Structural.ifc`, `bsi-Infra-Plumbing.ifc` | Small house, its structure, and a road sewer | none | buildingSMART International, CC BY 4.0 |

FDG drew the three isometric views and measured the three pipe lists from the models. Use these models to test software. They are not designs to copy: for example, the vents do not reach the roof.

## Left out, and why

| Item | Reason | Where to get it |
|---|---|---|
| DPWH standard drawings | The site checks for a human visitor, so a person must download them | [Standard designs](https://www.dpwh.gov.ph/DPWH/references/standard_design), [school buildings](https://www.dpwh.gov.ph/DPWH/references/standard_design/school_buildings), [rural water supply plan, DO 160 s. 2023](https://dpwh.gov.ph/DPWH/sites/default/files/issuances/do_160_s2023.pdf) |
| US Veterans Affairs standard details, 373 DWG files | The pages we read do not say whether the public may republish them. The titles and official links are in `data/us-va-standard-details-index.csv` | [VA index](https://www.wbdg.org/FFC/VA/VACAD/vadetails_index.pdf) |
| WHO sanitation guide, Rural Water Supply manual, USDA farm sewage guide | Their owners keep rights, or we saw no permission for use worldwide. Only facts are used, with credit | Links are in the data files |
| FreeCAD parts library | CC BY 3.0: every author must be credited, part by part | [FreeCAD library](https://github.com/FreeCAD/FreeCAD-library) |
| Plumbing, electrical, structural and fire code tables | Copyrighted, or not yet read at the source | The professional's own code book |

## Credits

- **CAD parts:** converted by FDG from the open library at [getcadcraft/library](https://github.com/getcadcraft/library/tree/663ab8af165362074721dcd5dd9c66f263426ac5), items under CC0 1.0. FDG kept the shapes and layers, and wrote new DXF and SVG files.
- **Sample models and test drawings:** [getcadcraft/civilcraft](https://github.com/getcadcraft/civilcraft/tree/a97dd6ed88a63672e507720071c00458f93b9ef5/fixtures), Copyright 2026 The Data Design Group, Inc., Apache 2.0, copied without change.
- **Apartment drawing:** [storytold/cadcraft](https://github.com/storytold/cadcraft/tree/3ba0dc3bdfd20155e9ac45078e792dbd3005c431/examples), Copyright 2026 ArtCraft Team and the CADCraft contributors. Its owners offer MIT or Apache 2.0. FDG uses it under MIT.
- **buildingSMART models:** [buildingSMART/Sample-Test-Files](https://github.com/buildingSMART/Sample-Test-Files/tree/5030f652e85d3e679b392fcb38bfa3328d6d9f79), (C) buildingSMART International Ltd., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Files copied without change. FDG added `bsi-` to the file names.
- **Skill texts:** [getcadcraft/mcp](https://github.com/getcadcraft/mcp/tree/5e8927cb9c4bff454033f9adf609c7ca910c4c5f/mcp/knowledge/0.16.0/skills), Apache 2.0, copied without change. They describe other programs. Read them as examples of good instructions, not as orders.
- **Source reports:** Republished courtesy of the National Institute of Standards and Technology.
  - Hunter RB (1940) Methods of Estimating Loads in Plumbing Systems. National Bureau of Standards, Building Materials and Structures Report BMS65. [PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/BMS/nbsbuildingmaterialsstructures65.pdf)
  - Hunter RB (1941) Water-Distributing Systems for Buildings. National Bureau of Standards, Building Materials and Structures Report BMS79. [PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/BMS/nbsbuildingmaterialsstructures79.pdf)
  - Wyly RS, Eaton HN (1961) Capacities of Stacks in Sanitary Drainage Systems for Buildings. National Bureau of Standards, Monograph 31. [PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/MONO/nbsmonograph31.pdf)
  - Beij KH (1934) Flow in Roof Gutters. National Bureau of Standards, Research Paper RP644. [PDF](https://nvlpubs.nist.gov/nistpubs/jres/12/jresv12n2p193_A2b.pdf)
  - Accessed 26 December 2026.

CadCraft, CivilCraft, BimCraft and related names are trademarks of The Data Design Group, Inc. AutoCAD and DWG are trademarks of Autodesk, Inc. FDG is not connected with these companies, and they do not endorse this library.

CC0 1.0 means FDG gives up its rights in the marked files as far as the law allows: [CC0 text](https://creativecommons.org/publicdomain/zero/1.0/legalcode). Licence texts for the copied files are in `licenses`.
