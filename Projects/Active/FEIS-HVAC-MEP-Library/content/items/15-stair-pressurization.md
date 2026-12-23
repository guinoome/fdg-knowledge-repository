---
id: stair-pressurization
number: 15
kind: calculator
version: 1
title: Stairwell Pressurization
summary: Estimate the fan airflow for a pressurized stair and check that doors can still be opened.
source: SRC-NISTIR-5132 | Section 2 (pressure differences, door force, buoyancy) and equation 6 (orifice flow)
source: SRC-FDG-METHOD | Door force from moments about the hinge
related: ventilation-exhaust duct-pressure-loss
---
## Before you start
!> This is life-safety equipment. The Fire Code in force, the fire authority and a licensed engineer decide the design pressures, the number of open doors and the test. Use these numbers for a first estimate only.
The fan must do two jobs. With all doors shut, it keeps the stair at a higher pressure than the floors. With some doors open, it must still push enough air through them to hold smoke back. At the same time the pressure must stay low enough for a person to open any door.

```tool stair-flow
title: Fan airflow
in floors | Doors into the stair | pcs | 10 | 1..200
in gap | Leakage area of one closed door | m² | 0.02 | 0.001..0.2 | A tight single door is about 0.01 to 0.02
in wall | Other leakage at each floor | m² | 0.003 | 0..0.5 | Cracks in walls and around pipes
in dp | Design pressure difference | Pa | 25 | 5..150
in open | Doors open at the same time | pcs | 1 | 0..20
in dw | Door width | m | 0.9 | 0.5..3
in dh | Door height | m | 2.1 | 1.5..4
in vel | Air speed wanted through open doors | m/s | 1 | 0..5
in margin | Margin for leaks and duct | % | 15 | 0..100
in t | Air temperature | °C | 30 | -10..50
let rho = rhodry(t,0)
let each = 0.65*sqrt(2*dp/rho)
out total* | Fan airflow | L/s | 0 | (closed+through)*(1+margin/100)
out cfm | Fan airflow | CFM | 0 | total*2.118880
out closed | Leakage through closed doors and walls | L/s | 0 | ((floors-min(open,floors))*gap+floors*wall)*each*1000
out through | Air through the open doors | L/s | 0 | min(open,floors)*dw*dh*vel*1000
stop open>floors | More doors are open than the stair has.
method: Leakage = 0.65 x area x square root of (2 x pressure / air density), the orifice equation.
method: Open doors = number x width x height x air speed. The two are added, plus the margin.
assume: The same pressure at every floor. Tall stairs need several injection points and a full analysis.
```

```tool door-force
title: Force to open a door
in dp | Pressure difference | Pa | 50 | 0..300
in dw | Door width | m | 0.91 | 0.5..2
in dh | Door height | m | 2.1 | 1.5..4
in knob | Knob to the door edge | m | 0.076 | 0.01..0.3
in closer | Force to beat the door closer | N | 45 | 0..150
in limit | Most force allowed | N | 133 | 20..300 | 133 N (30 lb) is the figure quoted by NIST from the Life Safety Code. Use the limit in your own code
out force* | Force at the knob | N | 0 | closer+dw*dw*dh*dp/(2*(dw-knob))
out dpmax | Highest pressure for that limit | Pa | 0 | max(0,(limit-closer)*2*(dw-knob)/(dw*dw*dh))
stop force>limit | Too hard to open. Lower the pressure, or fit relief dampers or fan speed control.
method: Moments about the hinge: force = closer + (width x area x pressure) / (2 x (width - knob distance)).
assume: The pressure acts evenly over the door, and the closer force is measured at the knob.
```

```tool stack-effect
title: Pressure from warm or hot air
intro: Hot smoke, or a building warmer or cooler than outdoors, makes its own pressure difference.
in h | Height above the neutral level | m | 1.82 | 0..400
in tc | Temperature on the cooler side | °C | 21 | -40..60
in th | Temperature on the hotter side | °C | 930 | -40..1200
out dp* | Pressure difference | Pa | 1 | 3460*(1/(tc+273.15)-1/(th+273.15))*h
warn th<tc | The hotter side is entered as cooler, so the sign is reversed.
method: Difference = 3460 x (1/T cool - 1/T hot) x height, with T in kelvin.
assume: Sea-level air pressure.
```
