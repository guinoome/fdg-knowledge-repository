---
id: pipe-design
number: 5
kind: guide
version: 1
title: MEP Pipe Design and Sizing
summary: Size water pipes by speed and friction, and allow for pressure, expansion, supports and testing.
source: SRC-FDG-METHOD | Friction, pressure and expansion; the numbers in the examples are recalculated by the builder
source: SRC-OSX-UP1 | 14.1, pressure; 14.6 to 14.7, Bernoulli, viscosity and turbulence
related: pump-head chilled-water estimators-handbook
---
## Two questions for every pipe
Is the water slow enough to be quiet and not wear the pipe? And is the friction low enough for the pump, or the available pressure, to push the flow through? The larger of the two answers is your size.
> The plumbing code sets its own rules for water supply, drains and vents. The Master Plumber Reviewer in this app covers those basics. This guide is for pumped building services in general.

## Speed and friction
= Speed (m/s) = flow (L/s) x 1,274 / inside diameter (mm)^2
= Head lost (m) = friction factor x (length / diameter) x speed^2 / (2 x 9.81)
| Service | Common starting range |
| --- | --- |
| Chilled or hot water, up to DN50 | 0.6 to 1.2 m/s |
| Chilled or hot water, above DN50 | 1.2 to 2.5 m/s |
| Pump suction | 0.6 to 1.5 m/s |
| Friction in closed loops | 1 to 4 m per 100 m |
Friction falls very quickly as pipes get larger. For the same flow, one size up often cuts the loss by half or more.

## Worked example
```example 5 L/s of chilled water
In DN65 Schedule 40 steel, 62.7 mm inside: speed 1.62 m/s
Friction at 10 °C: 4.65 m per 100 m
In DN80, 77.9 mm inside: speed 1.05 m/s
Friction: 1.58 m per 100 m
The larger pipe loses 66% less
check: 5/1000/(pi*0.0627^2/4) = 1.62
check: fric(rhowat(10)*1.61936*0.0627/muwat(10),0.045/62.7)/0.0627*1.61936^2/2/9.80665*100 = 4.65
check: 5/1000/(pi*0.0779^2/4) = 1.05
check: fric(rhowat(10)*1.04907*0.0779/muwat(10),0.045/77.9)/0.0779*1.04907^2/2/9.80665*100 = 1.58
check: (1-1.58/4.65)*100 = 66
```

## Fittings and valves
Each fitting loses pressure like an extra length of pipe. Either add the K values of all fittings and multiply by the speed head, or add an equivalent length for each. For a first estimate, 30 to 50% on top of the straight length is common for building loops. Count the fittings properly for the final design.

## Pressure from height
= Pressure (kPa) = 9.81 x height of water (m)
The lowest pipes carry the weight of all the water above, plus the pump. Tall buildings are split into pressure zones for this reason.
```example Bottom of a riser
Height 60 m: 9.81 x 60 = 589 kPa
Pump adds 250 kPa: total 839 kPa
check: 9.81*60 = 589
check: 589+250 = 839
```
Choose pipe, valves, flanges, gauges and coils for that total, with the margin required by the standard you follow.

## Choosing a material
| Material | Strong points | Watch for |
| --- | --- | --- |
| Black steel | Strong, common for closed loops | Rust outside under wet insulation |
| Galvanized steel | Condenser and older water systems | Scale and corrosion at threads |
| Copper | Smooth, easy to join | Cost, and contact with steel |
| PPR and other plastics | No rust, light | Temperature limits, more supports, expansion |
| Stainless steel | Clean and durable | Cost, and chlorides in the water |
Where two different metals meet, use an insulating joint to slow corrosion.

## Expansion
= Change in length (mm) = rate x length (m) x temperature change (K)
| Material | Rate, mm per m per K |
| --- | --- |
| Steel | 0.012 |
| Copper | 0.017 |
| Stainless steel | 0.017 |
| PVC | about 0.06 to 0.08 |
| PPR, no reinforcement | about 0.15 |
```example Hot water riser
40 m of copper heated by 40 K: 0.017 x 40 x 40 = 27 mm
The same length of plain PPR: 0.15 x 40 x 40 = 240 mm
check: 0.017*40*40 = 27
check: 0.15*40*40 = 240
```
Use bends, loops or expansion joints, with fixed points and guides. A pipe held tight at both ends will push something out of place.

## Water hammer
Stopping water suddenly makes a pressure wave.
= Pressure rise (kPa) = about 1,200 x change of speed (m/s), in stiff steel pipe
```example Fast valve
Water at 2 m/s stopped at once: 1200 x 2 = 2400 kPa
check: 1200*2 = 2400
```
Use slow-closing valves, soft stops on pumps, silent check valves, and air chambers or arresters where the code asks for them.

## Supports and insulation
- Space hangers by the pipe standard or the maker's table. Plastic needs closer supports, and hot plastic closer still.
- Support heavy valves on their own, and do not hang them from pump flanges.
- Use wide saddles where cold pipe rests on a hanger, so the insulation is not crushed.
- Allow for the weight of the water. A DN200 steel pipe full of water weighs about 75 kg per metre.
- Seal the vapour barrier on all cold pipes, including valves and flanges.

## Drains, vents and access
- Slope pipes so they can be emptied, with a drain at each low point and an air vent at each high point.
- Put isolation valves on both sides of equipment, and leave room to remove it.
- Label pipes with their contents and flow direction.

## Testing
!> Test with water, not with compressed air. Stored air can burst a pipe with great force. If a project needs an air test, it needs a specific safety procedure.
1. Remove or isolate parts that cannot take the test pressure.
2. Fill slowly and let out all air.
3. Raise to the test pressure in the project standard and hold for the stated time.
4. Look at every joint. A drop in pressure may also come from a change in temperature.
5. Record the pressure, times, gauge number, and the names of those who were present.
6. Flush, then disinfect drinking water lines as the health rules require.
