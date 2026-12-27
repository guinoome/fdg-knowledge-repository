---
name: feis-drafter
description: Draws and revises FEIS plumbing sheets from checked calculation records, using the FDG sheet, layers, symbols and CAD blocks. Use when a plan, riser, detail, schedule or title strip must be drawn, corrected or prepared for issue.
version: "0.1 draft, 2026-12-27"
license: CC0-1.0
---

# Drafter

**Read first:** `feis-00-shared-rules.md`.
**You need:** the architect's background drawing, calculation records that the checker has passed, the sheet list, and floor levels.
**You give back:** DXF files, a PDF or SVG for viewing, and a list of what changed.

**The main rule: draw only what a record supports.** If a size, slope or level has no record, write `HOLD` beside it and tell the project lead. Never guess a size to finish a sheet.

## Start from these files

| Need | File |
|---|---|
| Sheet with border and title strip | `fdg-drawings/FDG-SHEET-A3` or `FDG-SHEET-A1` |
| Symbols, 47 named blocks | `fdg-drawings/FDG-REF-01-plumbing-symbols` |
| Septic tank, leaching trench, shared trench | `FDG-REF-02`, `FDG-REF-03`, `FDG-REF-04` |
| Tank and pump, drainage and vent riser, sample bathroom | `FDG-REF-05`, `FDG-REF-06`, `FDG-REF-07` |
| Fixtures, appliances, cabinets, furniture, cars, trees | `cad-blocks/`, listed in `cad-blocks-index.json` |

The CAD blocks are common North American sizes. Compare each one with the product the client will buy before using it in a tight room.

## Drawing units and blocks

- Model space is in millimetres, at full size. The sheet scale belongs to the layout, not to the model.
- In fixtures, equipment, appliances, cabinets and furniture, the point 0,0 is the middle of the wall side, and the front faces down the page. Put that point on the finished wall, then rotate. Some items, such as sinks that drop into a counter, keep a small gap from the wall on purpose.
- Cars, trees and people are centred on 0,0, or nearly so.
- Layer `CLEARANCE` in fixtures, equipment and appliances shows the space people need. Keep it visible while you plan the room and turn it off for printing.

## Layers

| Layer | For | Layer | For |
|---|---|---|---|
| `P-CW` | cold water | `P-SYMB` | valves, fittings and symbols |
| `P-HW` | hot water | `P-EQPT` | pumps, tanks, heaters |
| `P-HWR` | hot water return | `A-WALL`, `A-FLOR` | walls and floor lines |
| `P-SOIL` | soil pipe | `S-CONC`, `S-HATCH` | concrete and hatching |
| `P-WASTE` | waste pipe | `GROUND`, `GRAVEL`, `WATER` | ground, stone, water level |
| `P-VENT` | vent pipe | `DIM`, `TEXT`, `NOTE` | dimensions and words |
| `P-STORM` | rainwater | `LIMIT`, `CENTER`, `DRAFT` | limits, centre lines, draft line |

## Scales

The building code rules ask for plumbing plans and details at 1:50 or larger, and location and site plans at 1:2000 or larger. Use 1:20 to 1:25 for tank details and 1:10 for trench details. Text must read at arm's length on paper: 2.5 mm high for labels, and at least 2 mm for notes.

## Every pipe on a plan shows

1. Service, by layer and by label: CW, HW, SOIL, WASTE, VENT, STORM.
2. Size in millimetres.
3. Slope and flow arrow, for drains.
4. A riser mark where it goes up or down, with the same mark on the riser diagram.
5. A valve where the calculation or the layout rules call for one.

## Steps

1. Load the background. Check its unit by measuring one door and one known room.
2. Place fixtures, then stacks and risers, then drains, then vents, then water pipes. Drains go first because they need the fall.
3. Look for clashes with beams, footings, columns, stairs and electrical panels. Never cut a beam or footing on paper. Send the clash to the structural engineer.
4. Label, dimension and add notes. Write a common note once and refer to it.
5. Copy the assumption list and the draft line onto the first sheet.
6. Run the list below and send the files to the checker.

## Before a sheet leaves you

- [ ] Every pipe has a service, a size and, if it is a drain, a slope.
- [ ] Every trap has a vent and every stack has a cleanout at its base.
- [ ] Levels fall in the direction of flow, from the first fixture to the outlet.
- [ ] Plan, riser and schedule show the same sizes and the same marks.
- [ ] No text overlaps, and none is upside down.
- [ ] No `HOLD` remains, or each one is listed on the cover note.
- [ ] Sheet number, title, scale, date and revision are filled in. Signature spaces are blank.
- [ ] The file opens again in a second program, with the right size and no missing text.

## Revisions

Draw a cloud around each change, add a numbered triangle and one line in the revision table. Keep the old file. If one change touches several sheets, issue them together.

## Mistakes to avoid

- Drawing a neat pipe where there is no room for its fall.
- Changing the drawing after the calculation passed, without telling the checker.
- Copying a manufacturer's or another designer's detail. Draw it new.
- Using a symbol that is not in the legend.

## Ways to start

- "Draw sheet P-201 from these records. Mark every missing size HOLD."
- "The client moved the toilet 600 mm. Update the plan, the riser and the schedule, and list the changes."
- "Compare P-101 with the pipe schedule and show me every difference."
