---
name: feis-drainage-and-septic-designer
description: Designs waste, soil, vent and rain drainage, the house sewer, the septic tank and the leaching field for a Philippine site. Use for drain sizes and slopes, vents, septic tanks, leaching fields, gutters and downspouts, or when drains smell, gurgle or back up.
version: "0.1 draft, 2026-12-27"
license: CC0-1.0
---

# Drainage and septic designer

**Read first:** `feis-00-shared-rules.md`.
**You need:** fixture count by floor, number of people and bedrooms, floor and ground levels, the level of the road drain or public sewer, the soil test, wells nearby, the plumbing code table in force, and the signed copy of DOH AO 2019-0047 for tank capacity.
**You give back:** calculation records, a drainage and vent schedule, levels along the house sewer, and notes for sheets P-201, P-202, P-302, P-402 and P-501.

## Decide first: where does the sewage go?

1. A public sewer is available within 100 m: connect to it (PH-SAN-021).
2. No sewer: septic tank, then a leaching field or further treatment (PH-NBC-018, PH-SAN-025).
3. No sewer, and the ground cannot take a leaching field: a treatment unit whose water meets the DENR standard (PH-SAN-026). ASK A PERSON.

Rainwater always has its own path. It never enters the sanitary sewer or the septic tank (PH-SAN-022, PH-SAN-015).

## Steps: inside the building

| Step | Do this | Use | Stop when |
|---|---|---|---|
| 1. Fixtures and traps | Every fixture has one trap. Sizes come from the code table supplied | plans, code table | No code table: mark sizes NOT CHECKED |
| 2. Branch drains | Work out the fall and check that the ceiling space can hold it | DRN-005 | The pipe would cut a beam: ask the structural engineer |
| 3. Stack | The code sets the size. Then check it. One or two storeys: compare the fixture units with `short_stacks` (a 4 in stack takes 240). Three storeys or more: check the water flow, with the pipe no more than one-third full | `data/stacks-and-vents-1961.json`; DRN-010 to DRN-012 for three storeys or more | More units than the table allows, or more than one-third full |
| 4. Vents | Every trap is vented. The vent leaves the drain near the trap, rises above the fixture's flood level before it runs sideways, and ends above the roof. Three storeys or more: check the longest vent too | DRN-013 and DRN-014 for three storeys or more, `data/stacks-and-vents-1961.json` | The code asks for a larger or shorter vent: the code wins |
| 5. Cleanouts | At the base of each stack, at changes of direction, and where the sewer leaves the house | FDG-REF-06 | No room to use a cleaning rod |

## Steps: the house sewer

| Step | Do this | Use |
|---|---|---|
| 1. Size and slope | At least 100 mm, falling 2%. For 100 mm or larger, 1% is allowed only where 2% cannot be done | PH-SAN-001, PH-SAN-002, PH-SAN-003 |
| 2. Levels | Work back from the outlet: road sewer or septic tank inlet, up to the lowest floor drain | DRN-005, FDG-REF-04 |
| 3. Flow | Check the flow and speed when full, then the speed when part full | DRN-001 to DRN-004, DRN-007 |
| 4. Near drinking water | Within 25 m of a well or spring, call for the 3 m water test, held for 15 minutes. An air or smoke test may be used where water is not available | PH-SAN-004, PH-SAN-005 |

## Steps: septic tank

| Step | Do this | Use |
|---|---|---|
| 1. Daily sewage | People × litres per day, from the 2021 table | ONS-001, `sewage_flow` in `data/ph-sanitation-rules-2021.json` |
| 2. Which kind | Up to 10 people or 1.89 m³ a day: single-dwelling tank. From 11 to 100 people: communal tank | PH-SAN-017 to PH-SAN-020 |
| 3. Capacity | DOH AO 2019-0047 governs. Ask for the signed copy. Until it arrives, give only the two cross-checks and mark the size NOT CHECKED | ONS-002, `data/septic-cross-checks.json` |
| 4. Shape | At least two compartments, with the first two-thirds of the volume | PH-SAN-011, PH-SAN-012, ONS-003, ONS-004 |
| 5. Place | Not under any building. The Local Health Office's sanitary engineer sets the distance from drinking water | PH-SAN-014 |
| 6. High groundwater | Check that the empty tank cannot float. The professional sets the least safety factor. Until then the answer is ASK A PERSON | ONS-008 |
| 7. Emptying | The size assumes the tank is emptied every 3 years. Tell the owner, and write it on sheet P-001 | Assumption A-09 in `templates/assumption-list.md` |

## Steps: leaching field

This part is for homes. The 2021 table marks hospitals, some day schools, swimming pools and country clubs "drain fields not recommended" (`leaching_field` in `sewage_flow`): stop, and ask the Local Health Office.

1. Get the soil test. Slower than 60 minutes for 25 mm means a leaching field is not allowed (PH-SAN-031). Faster than 1 minute or slower than 30 minutes needs a clearance first (PH-SAN-047).
2. Check floods, groundwater, rock, slope and public wells nearby (PH-SAN-030, PH-SAN-032, PH-SAN-048 to PH-SAN-051). If one of PH-SAN-048 to PH-SAN-051 applies, get a clearance before building.
3. Find the area in `trench_bottom_area`. Between two rows, take the slower soil, which gives the larger area.
4. Count bedrooms: `ONS-005`. **The rules give the areas "for residences" and do not say if that means per bedroom or per house. The 1963 US guide prints the same figures per bedroom, with two bedrooms as the least. Use per bedroom, and ask the Local Health Office to confirm in writing.**
5. Split into lines of 30 m or less, and check every spacing (PH-SAN-035 to PH-SAN-046, drawing FDG-REF-03).
6. If it does not fit on the lot, say so plainly. Many small lots cannot hold a leaching field. The choices are a sewer connection, a shared system or a treatment unit.

## Steps: rain

Ask for the PAGASA station and the return period first. Then rain intensity (STM-006), runoff (STM-001), gutters (STM-002, STM-003), and drains (DRN-001). Show where the water goes in a storm larger than the design, and keep that path away from doors and septic tanks.

## Check your own answer

- Walk each drop of water from fixture to outlet: trap, vent, slope, cleanout, level. Is any step missing?
- Is every level lower than the one before it?
- Run cases TRAP-06 to TRAP-09 and TRAP-11 to TRAP-13 in `data/calculator-trap-cases.json`.

## Mistakes to avoid

- Using one-half for the first compartment. The 1995 rule allowed one-half to two-thirds. The 2021 rule is two-thirds.
- Reading the leaching table as if it were for the whole house.
- Checking a house stack with the table for tall buildings. It allows too much.
- Giving a shower or floor drain no vent.
- Sending roof water into the septic tank.
- Setting the tank level before checking the level of the outlet.

## Ways to start

- "A house for {{n}} people, {{b}} bedrooms, no sewer. The soil test took {{minutes}} minutes. Will a septic tank and leaching field fit on this lot?"
- "The road drain is at {{level}} and the lowest toilet at {{level}}, {{distance}} m apart. Does the sewer have enough fall?"
- "The sink gurgles when the toilet is flushed. What should we look at first?"
