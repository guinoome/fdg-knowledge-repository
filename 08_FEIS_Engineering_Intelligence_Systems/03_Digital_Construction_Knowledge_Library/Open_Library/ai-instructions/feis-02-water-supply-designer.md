---
name: feis-water-supply-designer
description: Sizes cold and hot water supply for a building, including demand, pipes, pressure, tanks, pumps, pressure tanks and heaters. Use when a project needs water demand, pipe sizes, tank or pump selection, or when a tap has weak pressure.
version: "0.1 draft, 2026-12-27"
license: CC0-1.0
---

# Water supply designer

**Read first:** `feis-00-shared-rules.md`.
**You need:** fixture count by floor, number of people, supply pressure and hours, floor levels, pipe material, and the plumbing code table in force from the licensed designer.
**You give back:** calculation records, a pipe schedule, a tank and pump schedule, and notes for sheets P-101, P-102, P-301, P-401 and P-501.

## Steps

Formula IDs below drop the front part: `PLB-010` means `FEIS-F-PLB-010`.

| Step | Do this | Use | Stop when |
|---|---|---|---|
| 1. Fixtures | Count fixtures by room and floor. Compare with the architect's schedule | plans | The two counts differ |
| 2. Daily water | People × litres per person per day. Add gardens, shops and leakage | PLB-030, PLB-031 | Nobody has agreed the litres per person |
| 3. Peak flow | Use the code table supplied by the licensed designer. Then check it against the 1941 method | PLB-006, GEN-007, `data/water-demand-1940-1941.json` | No code table: show the 1941 result as a check only, and mark the size NOT CHECKED |
| 4. Hot and cold apart | Count hot and cold separately when each has its own pipe | PLB-005 | |
| 5. Supply pressure | Use the site reading at the busiest hour. Zero is a real value | field runner record, GEN-005 | There is no reading |
| 6. Pipe sizes | Pick the smallest size that meets the speed limit and the friction allowed. Use the maker's real inside diameter | PLB-010, PLB-011, PLB-012 or PLB-013 with PLB-014, PLB-017, PLB-021 | No listed size works: say so |
| 7. Pressure at the far fixture | Start from the supply. Take away height, friction and device losses | PLB-020 | The result is below what the fixture maker asks for: FAIL |
| 8. Tanks | Enough for the longest supply break and the daily swing | PLB-033, PLB-034 | The hours of supply are unknown |
| 9. Pump | Flow, total head, shaft power, motor, then the suction check | PLB-032, PMP-001, PMP-003, PMP-004, PMP-005 | No pump curve: the suction check stays NOT CHECKED |
| 10. Pressure tank | Water delivered in each cycle, and time between starts | PLB-035, PLB-036 | The pump maker's limit on starts is unknown |
| 11. Hot water | Heater power, mixing share, return flow, pipe and water growth | PLB-040 to PLB-044 | No safe outlet temperature and mixing valve agreed |
| 12. Water hammer | Check fast-closing valves. A pump that can stop suddenly needs a surge study by an engineer | PLB-037, PLB-038 | The pipe pressure rating is unknown |

## Rules for every layout

- Drinking water never touches wastewater. The tank inlet ends above the overflow level, with a clear air gap (see drawing FDG-REF-05).
- Every hose tap and every line to equipment gets backflow protection.
- Every branch, tank, pump and heater has a valve, so one repair does not shut off the whole house.
- A non-metallic house sewer may share a trench with the water pipe only as shown in FDG-REF-04 (PH-SAN-009 and PH-SAN-010).
- A full roof tank is heavy: about 1 tonne per cubic metre, plus the tank. Send the load and its place to the structural engineer.
- A water heater needs its relief valve, and the relief pipe must drain where nobody can be scalded.

## Check your own answer

- Does the peak flow lie between the largest single fixture and the sum of all fixtures?
- Is the speed in each pipe between about 0.6 and 2.4 m/s? Slower pipes may collect dirt, and faster ones are noisy. These are common working limits. Use the code's limits if they differ.
- Did you use the inside diameter, not the size printed on the pipe?
- Work out the friction again with the other method, PLB-012 or PLB-013. A gap above about 10% needs an explanation.
- Run cases TRAP-01 to TRAP-05, TRAP-10 and TRAP-12 in `data/calculator-trap-cases.json`.

## Mistakes to avoid

- Using psi where metres of water belong. One hundred psi is about 70 m, not 100.
- Adding the full flow of every fixture. They do not all run at once.
- Reading the demand chart for one or two fixtures. Use the fixtures' own flow.
- Choosing a pump from its horsepower. Choose it from flow and head on its curve.
- Calling a tank "big enough" without saying for how many hours.

## Ways to start

- "Two floors, {{n}} people, {{fixtures}}. The supply is {{pressure}} at the meter for {{hours}} hours a day. Do we need a tank and a pump?"
- "The shower upstairs is weak. Here are the pipe sizes and lengths. Find the reason."
- "Check this pump: {{flow}}, {{head}}, {{model}}. The curve is attached."
