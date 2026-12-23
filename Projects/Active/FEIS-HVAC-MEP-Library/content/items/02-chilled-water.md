---
id: chilled-water
number: 2
kind: guide
version: 1
title: Chilled Water System Design
summary: How chillers, pumps, towers and coils work together, and how to size the main flows.
source: SRC-FDG-METHOD | Heat and water balances; the numbers in the examples are recalculated by the builder
source: SRC-FEMP-OM3 | 9.4, chillers; 9.5, cooling towers
source: SRC-UFC-341001 | 2-12.1, block loads for central equipment
related: pump-head pipe-design maintenance-checklists ac-energy
---
## The big picture
A chiller makes cold water. Pumps send it to coils in air handlers and fan coils, where it picks up heat and returns warmer. The chiller throws that heat, plus its own motor heat, to the outdoor air. It does so directly in an air-cooled chiller, or through a cooling tower in a water-cooled one.
| | Air-cooled | Water-cooled |
| --- | --- | --- |
| First cost | Lower | Higher, with tower and pumps |
| Energy use | Higher | Lower |
| Water use | None | Needs make-up water and treatment |
| Best for | Small and medium plants, scarce water | Large plants with long hours |

## How much water to pump
= Flow (L/s) = cooling (kW) / (4.19 x water temperature rise in K)
A bigger temperature rise means less water, smaller pipes and smaller pumps. The coils must be chosen to give that rise.
```example Flow for a 350 kW plant
350 kW is 99.5 tons
At a rise of 5.5 K: 350 / (4.19 x 5.5) = 15.2 L/s
At a rise of 8 K: 350 / (4.19 x 8) = 10.4 L/s
The larger rise needs 31% less water
check: 350/3.516853 = 99.5
check: 350/(4.19*5.5) = 15.2
check: 350/(4.19*8) = 10.4
check: (1-5.5/8)*100 = 31
```

## Choosing a pumping arrangement
- **Constant flow:** simple, with three-way valves at the coils. The pump uses full power all day. Fine for very small plants only.
- **Primary and secondary:** small pumps keep the chiller flow steady, and speed-controlled pumps serve the building. Easy to run and forgiving.
- **Variable primary:** one set of speed-controlled pumps does both jobs. It saves space and energy, but needs flow meters, a bypass valve and careful control so that the chiller never drops below its minimum flow.
> Ask the chiller maker for the minimum flow, the maximum flow and how fast the flow may change.

## Selecting the chillers
1. Start from the block load of the building, not the total of the room peaks.
2. Choose the number of machines so that the smallest load, such as a weekend, can be met without constant stopping and starting.
3. Decide what happens when one chiller is out of service, and write it down.
4. Compare machines at part load as well as full load, because most hours are at part load.
5. Check capacity at your water temperatures and your outdoor design condition.
A chiller works against the gap between the evaporator and condenser temperatures, called the lift. Warmer chilled water or cooler condenser water means less lift and less power. The US energy department's guide gives a gain of up to about 2 to 3% when condenser water is 2 to 3 °F cooler on a centrifugal machine.

## Condenser water and the cooling tower
The tower must reject the building heat plus the compressor power. As a rough guide, that is 1.2 to 1.3 times the cooling load for an electric chiller.
The tower cools by evaporation, so its limit is the outdoor wet-bulb temperature and not the dry-bulb. Water leaves by evaporation, by blowdown and by drift.
= Blowdown = evaporation / (cycles of concentration - 1)
= Make-up = evaporation + blowdown + drift
Cycles of concentration compare the minerals in the tower water with those in the make-up water. Many towers run at 2 to 4 cycles, and 6 or more may be possible with good treatment.
```example Make-up water at 3 and 6 cycles
Evaporation, taken as 100 L
At 3 cycles: blowdown 100 / 2 = 50 L, make-up 150 L
At 6 cycles: blowdown 100 / 5 = 20 L, make-up 120 L
Make-up falls by 20%
check: 100/(3-1) = 50
check: 100+100/(3-1) = 150
check: 100/(6-1) = 20
check: 100+100/(6-1) = 120
check: (1-120/150)*100 = 20
```
!> Warm tower water can grow Legionella bacteria, which cause a dangerous lung infection. A water treatment programme, drift eliminators and regular cleaning are essential, not optional.

## Pipes, valves and accessories
- Size pipes for speed and friction with the pump head calculator.
- Use two-way control valves in variable-flow systems. Size them for pressure drop, not for the pipe size.
- Fit strainers before pumps and control valves, and air vents at every high point.
- Fit an expansion tank on the suction side of the pumps. Only one point in a closed loop should hold the reference pressure.
- Insulate cold pipes with a sealed vapour barrier. Any gap lets in humid air, which condenses and corrodes the pipe under the insulation.
- Provide thermometer and pressure points on both sides of every chiller, pump and large coil.

## The low temperature rise problem
Many plants return water colder than designed. The pumps then move more water than needed and extra chillers start early. Look for:
- Three-way valves or open bypasses mixing cold supply into the return.
- Dirty coils, or coils chosen for a small temperature rise.
- Supply air set colder than needed, which holds valves wide open.
- Control valves that leak or cannot close against the pump pressure.

## Testing and handover
1. Clean and flush the pipes, with the chillers and coils bypassed.
2. Pressure test and record the pressure, time and result.
3. Fill, vent and treat the water.
4. Check pump rotation, then balance the flows.
5. Run the chillers and record water temperatures, pressures, flow and power.
6. Test every safety: flow switch, freeze protection and high pressure.
7. Hand over the records. They are the baseline for finding faults later.

## Quick fault guide
| What you see | Look first at |
| --- | --- |
| High condenser pressure | Dirty tubes, low tower flow, air in the condenser, hot tower water |
| Low evaporator pressure | Low water flow, dirty tubes, low refrigerant charge |
| Chiller stops and starts | Load too small, too little water in the loop, sensor position |
| Pump noise like gravel | Cavitation: blocked strainer or low suction pressure |
| Some rooms warm, others cold | Air in pipes, poor balance, stuck valve |
