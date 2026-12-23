---
id: duct-design
number: 3
kind: guide
version: 1
title: Duct Design and Sizing
summary: Lay out, size and check a duct system that is quiet, balanced and cheap to run.
source: SRC-FDG-METHOD | Friction and fitting losses; the numbers in the example are recalculated by the builder
source: SRC-UFC-341001 | 2-12.4, design method, straight duct before VAV boxes and flexible duct limits; 603.18 and 603.19
source: SRC-OSTI-DUCT | Pressure loss when flexible duct is compressed
related: duct-pressure-loss cooling-load ventilation-exhaust ahu-selection
---
## What good ductwork does
It brings the right airflow to every room, without noise, at the lowest fan power that the space allows. Most problems on site come from three things: too little ceiling space, sharp fittings, and flexible duct that is too long or crushed.

## Lay it out first
1. Mark the airflow for every outlet on the plan.
2. Put the main duct through the middle of the loads and keep it as straight as possible.
3. Keep branches short and similar in length, so that balancing is easy.
4. Check beams, lights, pipes and access panels with the other trades before you size anything.
5. Mark fire walls. Ducts through them need fire dampers and access doors as the code requires.

## Three ways to size
- **Equal friction:** every section is sized for the same loss per metre. Simple and good for most low-pressure systems.
- **Static regain:** each section is sized so that the pressure recovered by slowing the air pays for the next section. Better for long, high-speed systems, usually with software.
- **Constant speed:** used for dust and fume exhaust, where the air must stay fast enough to carry the particles.

## Equal friction, step by step
1. Pick a friction rate. About 0.6 to 1.0 Pa per metre is common for low-pressure supply ducts.
2. Pick a speed limit for noise.
3. Size every section from its airflow. Use the duct sizing calculator.
4. Change round sizes to rectangles only where height is limited, and keep the width under four times the height.
5. Add up the loss on the longest or worst path, fittings included. This sets the fan pressure.
6. Compare the other branches. Where one has much less loss, make it smaller or fit a balancing damper.
| Place | Speed, common starting range |
| --- | --- |
| Main duct near rooms | 5 to 7 m/s |
| Branch duct | 3 to 5 m/s |
| Final connection to an outlet | 2 to 3 m/s |
| Main duct in a plant room | 7 to 10 m/s |
| Outdoor air louvre, face area | 2 to 2.5 m/s |

## Straight duct and fitting losses
= Velocity pressure (Pa) = air density x speed^2 / 2
= Straight loss = friction factor x (length / diameter) x velocity pressure
= Fitting loss = C x velocity pressure
Because the loss follows the square of the speed, a small duct is expensive for its whole life.
```example Loss on one path
Airflow 500 L/s in a 315 mm round duct: speed 6.42 m/s
Velocity pressure at 1.2 kg/m³ = 24.7 Pa
Straight run: 20 m at 1.46 Pa/m = 29.2 Pa
Three smooth elbows at C 0.25 and one take-off at C 0.8: total C 1.55
Fittings = 38.3 Pa
Path total = 67.5 Pa
check: 0.5/(pi*0.315^2/4) = 6.42
check: 1.2*6.42^2/2 = 24.7
check: fric(1.2*6.4158*0.315/muair(20),0.09/315)/0.315*1.2*6.4158^2/2 = 1.46
check: 20*1.46 = 29.2
check: 3*0.25+0.8 = 1.55
check: 1.55*24.7 = 38.3
check: 29.2+38.3 = 67.5
```
Here the fittings lose more than the straight duct. That is normal in a building, and it is why fittings deserve the most care.

## Fittings that save pressure
- Use smooth elbows with a centre radius of 1.5 times the diameter or width where they fit.
- Fit turning vanes when a square elbow cannot be avoided.
- Take branches off with a 45 degree entry or a conical tap, not a straight butt joint.
- Change size gradually. Do not put a take-off, elbow or damper right after another fitting.
- Leave straight duct after the fan. An elbow at the fan outlet can waste a large share of its pressure.
- Give a VAV box at least four duct diameters of straight duct before its inlet.

## Flexible duct
Use it only for the last short connection. Pull it tight, support it, and keep bends wide. In tests reported by a US national laboratory, moderate compression, of the kind often seen on site, raised the pressure loss by about four times, and more compression by close to ten.

## Outlets and return air
- Choose diffusers for throw, noise and pressure loss at the real airflow, not by neck size alone.
- Provide a clear return path from every closed room: a duct, a transfer grille or a door grille.
- A room with supply air and no return path is under pressure. It gets less air and its door slams.

## Sealing, insulation and materials
- Seal all joints. Leaking air has already been cooled, moved and paid for.
- Insulate supply ducts, with the vapour barrier on the outside and its joints sealed.
- Line or silence only where noise needs it, and keep linings dry.
- Follow the sheet metal standard named in the project for thickness, stiffening and hangers.

## Dampers and balancing
Use opposed-blade dampers to control airflow and parallel-blade dampers for open or closed duty. Fit a balancing damper in every branch, away from the outlet, so that its noise does not reach the room.
1. Set the fan near its design airflow.
2. Measure every branch, and find the one with the lowest share of its design flow.
3. Leave that damper open and bring the others down to the same share.
4. Reset the fan speed and record the final readings.
