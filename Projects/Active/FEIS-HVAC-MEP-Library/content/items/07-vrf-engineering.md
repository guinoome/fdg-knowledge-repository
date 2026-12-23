---
id: vrf-engineering
number: 7
kind: guide
version: 1
title: VRF Engineering
summary: Design a VRF system from room loads to pipe layout, refrigerant safety, installation and commissioning.
source: SRC-FDG-METHOD | Ratios, corrections and refrigerant checks; the numbers in the example are recalculated by the builder
source: SRC-UFC-341001 | 2-13.2 to 2-13.5, refrigerant safety, joints, pressure and vacuum tests; 1101, connected spaces
source: SRC-R410A-LIMIT | Refrigerant concentration limit for R-410A
related: vrf-workbook vrf-fundamentals cooling-load maintenance-checklists
---
## When VRF fits
VRF suits buildings with many rooms that need separate control and do not all peak together, such as offices, hotels, clinics and large homes. It needs little ceiling space, because it moves refrigerant instead of large ducts.
It is a weaker choice for one large open space, for very high outdoor-air needs, or where the refrigerant charge cannot be kept safe in small rooms.

## Design steps
1. Work out the load of every room, and the time it peaks.
2. Group rooms into systems. Mix rooms with different peak times on one system.
3. Choose indoor units for each room's sensible and latent load, not only the total.
4. Add the highest load that occurs at one time, and choose the outdoor unit.
5. Correct the outdoor unit for temperature, connection ratio, pipe length and height.
6. Draw the pipes and check every length and height against the maker's limits.
7. Work out the added refrigerant and check the smallest room.
8. Plan outdoor air, drains, power and controls.
Keep the maker's selection printout with the calculation.

## Connection ratio
= Connection ratio (%) = total indoor unit capacity / outdoor unit capacity x 100
Many makers allow a range such as 50 to 130%. A ratio above 100% works only when rooms peak at different times. If all rooms need full cooling together, each gets less than its rating.

## Correcting the capacity
Catalogue capacity is given at standard conditions. On site it changes with the outdoor temperature, the indoor wet bulb, the length of pipe and the height between units.
```example Checking an outdoor unit
Outdoor unit rated 40 kW, indoor units total 46 kW: ratio 115%
Correction for outdoor temperature 0.96 and for piping 0.93
Corrected capacity: 40 x 0.96 x 0.93 = 35.7 kW
Room loads total 38 kW, and 90% occur together: 34.2 kW
Spare capacity 1.5 kW, or 4%
check: 46/40*100 = 115
check: 40*0.96*0.93 = 35.7
check: 38*0.9 = 34.2
check: 35.7-34.2 = 1.5
check: 1.5/34.2*100 = 4
```
This passes, but with little to spare. A longer pipe run would fail it.

## Pipe layout rules
Every maker sets limits for these. Write the limit beside your value on the drawing.
- Total length of all pipes.
- Longest run from the outdoor unit to the farthest indoor unit, actual and equivalent.
- Length from the first branch to the farthest indoor unit.
- Height between outdoor and indoor units, above and below.
- Height between indoor units on one system.
Use only the maker's branch joints, mount them in the position shown in the manual, and leave the straight length it asks for before and after each joint.

## Refrigerant safety
If a pipe fails, the whole charge of the system can escape into one room. The gas is heavier than air and pushes the air out, and some types can burn.
= Concentration (g/m³) = total charge (kg) x 1,000 / room volume (m³)
```example Smallest bedroom
System charge 14 kg. Room 12 m² with a 2.7 m ceiling = 32.4 m³
Concentration = 432 g/m³
The limit for R-410A is about 420 g/m³, so this room fails
Smallest floor area at that ceiling height = 12.3 m²
check: 12*2.7 = 32.4
check: 14*1000/32.4 = 432
check: 14*1000/420/2.7 = 12.3
```
Ways to fix it: split the system, move the pipe or unit out of the small room, connect it openly to a larger space, or add detection and ventilation as the safety standard allows.
!> Rooms where people sleep and care facilities need extra care, and flammable refrigerants such as R-32 have much lower limits and more rules. Use the safety standard in force and the maker's instructions.

## Outdoor air
Most indoor units only recirculate room air. Bring in outdoor air with a separate unit that cools and dries it, or with a heat recovery ventilator. Do not send hot, humid outdoor air straight into a standard indoor unit unless the maker allows it.

## Pipe installation
1. Keep pipes clean, dry and capped. Dirt and moisture destroy compressors.
2. Cut with a tube cutter, remove burrs, and blow out the pipe.
3. Braze with dry nitrogen flowing gently through the pipe. This stops black scale from forming inside.
4. Insulate the liquid and gas pipes separately, and seal every joint in the insulation.
5. Support the pipes and allow for expansion.
6. Pressure test in steps with dry nitrogen, to the pressure in the maker's manual. Correct the reading for temperature.
7. Pull a deep vacuum, close the pump off and check that the vacuum holds.
8. Weigh in the added refrigerant and write the amount on the unit's label.
!> Use only dry nitrogen for pressure tests. Oxygen or compressed air mixed with oil can explode.

## Drains, power and controls
- Slope drains at least 1 in 100, support them so they do not sag, and test them with water.
- Give each outdoor unit its own correctly sized breaker. Indoor units on one system should share a supply arranged as the maker requires.
- Keep communication cable away from power cable, use the type in the manual, and never connect mains voltage to it.
- Record the address of each indoor unit on the plan.

## Commissioning
1. Confirm that the pressure test, vacuum and charge records are complete.
2. Power the outdoor units long enough to warm the compressor oil before starting. Follow the manual's time.
3. Run the maker's test mode and save the results.
4. Check that each controller works the right indoor unit.
5. Measure entering and leaving air at each unit.
6. Check drains, noise and vibration.
7. Hand over drawings with real pipe lengths, the final charge and the settings.
