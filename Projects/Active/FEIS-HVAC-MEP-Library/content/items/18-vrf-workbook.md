---
id: vrf-workbook
number: 18
kind: calculator
version: 1
title: VRF Selection Workbook
summary: List the rooms, check the connected ratio and outdoor unit, work out the added refrigerant, and check the smallest room.
source: SRC-FDG-METHOD | Sums and ratios shown in each result
source: SRC-R410A-LIMIT | Refrigerant concentration limits
source: SRC-UFC-341001 | 2-13.2, refrigerant leakage calculations; 2-13.4, piping and joints
related: vrf-engineering vrf-fundamentals load-and-duct
---
## How to use it
List every indoor unit with its room load. Then set the outdoor unit and the correction factors from the maker's tables. The totals show whether the match is right before you ask for a selection printout.
> Correction factors, connection limits and pipe charges differ for every brand and model. Always take them from the maker's engineering data.

```register vrf-schedule
title: Indoor unit schedule
book: System
entry: Indoor unit
set outdoor | Outdoor unit rated capacity | kW | 40 | 1..1000
set ctemp | Correction for outdoor temperature | % | 100 | 40..120
set cpipe | Correction for pipe length and height | % | 95 | 40..100
set together | Peak loads that happen together | % | 90 | 30..100
set ratiomax | Highest connection ratio allowed | % | 130 | 50..200
field room! | Room | text
field load | Room cooling load, kW | number | 5 | 0..500
field model | Indoor unit type or model | text
field cap | Indoor unit capacity, kW | number | 5.6 | 0..200
field qty | Number of units | number | 1 | 0..100
calc total_cap* | Capacity installed | kW | 1 | cap*qty
calc cover | Capacity against load | % | 0 | cap*qty/load*100
total ratio* | Connection ratio | % | 0 | sum_total_cap/outdoor*100
total indoor | Indoor units, total | kW | 1 | sum_total_cap
total loads | Room loads, total | kW | 1 | sum_load
total peak | Peak load at one time | kW | 1 | sum_load*together/100
total available | Outdoor unit after corrections | kW | 1 | outdoor*ctemp/100*cpipe/100
total spare | Capacity to spare | kW | 1 | available-peak
total ratio_left | Room left under the ratio limit | % | 0 | ratiomax-ratio
line: {load} kW load
share: {room}: load {load} kW, {qty} x {model} at {cap} kW
```

```tool refrigerant-charge
title: Added refrigerant
intro: The outdoor unit is filled at the factory for a short pipe run. Longer liquid pipes need more. Enter the charge per metre from the maker's manual for each liquid pipe size you use.
in factory | Charge in the outdoor unit | kg | 11 | 0..500
in l1 | Liquid pipe, first size | m | 40 | 0..2000
in g1 | Charge for that size | g/m | 60 | 0..2000 | From the maker's manual
in l2 | Liquid pipe, second size | m | 30 | 0..2000
in g2 | Charge for that size | g/m | 30 | 0..2000
in l3 | Liquid pipe, third size | m | 0 | 0..2000
in g3 | Charge for that size | g/m | 0 | 0..2000
in units | Extra for indoor units or other | kg | 0 | 0..200
out total* | Total refrigerant in the system | kg | 2 | factory+added
out added | Refrigerant to add on site | kg | 2 | (l1*g1+l2*g2+l3*g3)/1000+units
method: Added charge = sum of (liquid pipe length x charge per metre), plus any allowance from the maker.
assume: The per-metre values are examples only. They change with the refrigerant and the brand.
```

```tool refrigerant-room
title: Smallest room check
intro: If the whole charge leaks into one room, will it stay under the limit?
in charge | Total refrigerant in the system | kg | 14 | 0.1..1000
in area | Floor area of the smallest room | m² | 16 | 1..5000
in height | Ceiling height | m | 2.7 | 1.5..20
in limit | Concentration limit | g/m³ | 420 | 1..5000 | About 420 for R-410A. R-32 is far lower, roughly 65 to 80, and has more rules. Confirm it in the current safety standard
out conc* | Concentration if it all leaks | g/m³ | 0 | charge*1000/(area*height)
out minvol | Smallest safe room volume | m³ | 1 | charge*1000/limit
out minarea | Smallest safe floor area at that height | m² | 1 | minvol/height
stop conc>limit | Over the limit. Use smaller systems, connect the room to a larger space, or add detection and ventilation as the code allows.
warn and(conc<=limit,conc>limit*0.8) | Close to the limit. Check the final pipe lengths again.
method: Concentration = total charge / room volume. The full charge of one system is assumed to leak into the room.
assume: One closed room. Doors, plenums and ducts that join spaces change the result; follow the safety standard in force.
```
