---
id: duct-pressure-loss
number: 12
kind: calculator
version: 1
title: Duct Pressure Loss and Sizing
summary: Size round and rectangular ducts, add up straight-run and fitting losses, and find the fan pressure and motor.
source: SRC-FDG-METHOD | Darcy-Weisbach with the Colebrook friction factor
source: SRC-OSTI-DUCT | Roughness of flexible duct, and the extra loss when it is compressed
source: SRC-UFC-341001 | 2-12.4, duct design method
related: duct-design ventilation-exhaust load-and-duct
---
## How to use it
Work in this order: size each section, find the loss in the straight runs, add the fittings, then total the longest or worst path to size the fan.

```tool duct-size
title: Size a duct
intro: Finds the round size for your friction rate, checks the speed, then gives a rectangular size that fits the ceiling space.
in q | Airflow | L/s | 500 | 5..100000
in rate | Target friction rate | Pa/m | 0.8 | 0.1..10 | About 0.6 to 1.0 is common for low-pressure systems
in vmax | Highest speed allowed | m/s | 7 | 1..25 | Set by noise. Lower near rooms, higher in plant rooms
in hmax | Largest duct height that fits | mm | 300 | 100..3000
in rough | Inside roughness | mm | 0.09 | 0.0015..5 | Galvanized steel about 0.09; stretched flexible duct about 0.9 or more
in t | Air temperature | °C | 20 | -10..60
in z | Height above sea level | m | 0 | 0..4000
let rho = rhodry(t,z)
let dfric = solve(d,0.02,6,fric(rho*(q/1000/(pi*d^2/4))*d/muair(t),rough/1000/d)/d*rho*(q/1000/(pi*d^2/4))^2/2-rate)*1000
let dvel = sqrt(4*q/1000/vmax/pi)*1000
let dneed = max(dfric,dvel)
out dround* | Round duct, next standard size | mm | 0 | next(dneed,100,125,150,160,200,250,300,315,355,400,450,500,560,600,630,710,800,900,1000,1120,1250,1400,1600,1800,2000,2240,2500)
out dexact | Smallest round size that works | mm | 0 | dneed
out vround | Speed in the round duct | m/s | 2 | q/1000/(pi*(dround/1000)^2/4)
out wexact | Rectangular width at that height | mm | 0 | solve(w,20,30000,1.3*(w*hmax)^0.625/(w+hmax)^0.25-dneed)
out wround | Rectangular width, rounded up | mm | 0 | ceil(wexact/50)*50
out vrect | Speed in the rectangular duct | m/s | 2 | q/1000/(wround*hmax/1e6)
out aspect | Width to height ratio | : 1 | 1 | max(wround/hmax,hmax/wround)
warn aspect>4 | The duct is very flat (over 4 to 1). It uses more metal, loses more pressure and can drum. Allow more height or split the duct.
warn dvel>dfric | Speed, not friction, sets this size.
method: The round size is solved so that its friction loss equals your target, using Darcy-Weisbach and Colebrook.
method: It is raised if the speed would pass your limit, then rounded up to a standard size.
method: The rectangular size has the same friction loss at the same airflow: De = 1.30 (W x H)^0.625 / (W + H)^0.25.
assume: Dry air at the stated temperature and height. Straight, clean duct.
```

```tool duct-straight
title: Loss in a straight duct
choice shape | Duct shape | Round=0 ; Rectangular=1
in q | Airflow | L/s | 500 | 1..200000
in d | Diameter | mm | 315 | 50..4000 | | shape==0
in w | Width | mm | 400 | 50..5000 | | shape==1
in h | Height | mm | 250 | 50..5000 | | shape==1
in len | Length | m | 20 | 0.1..2000
in rough | Inside roughness | mm | 0.09 | 0.0015..5 | Galvanized steel about 0.09; stretched flexible duct about 0.9 or more
in t | Air temperature | °C | 20 | -10..60
in z | Height above sea level | m | 0 | 0..4000
let area = if(shape==0,pi*(d/1000)^2/4,w*h/1e6)
let dh = if(shape==0,d/1000,2*w*h/(w+h)/1000)
let rho = rhodry(t,z)
let re = rho*(q/1000/area)*dh/muair(t)
let f = fric(re,rough/1000/dh)
out dp* | Loss over this length | Pa | 1 | f/dh*rho*(q/1000/area)^2/2*len
out rate | Loss per metre | Pa/m | 2 | dp/len
out v | Air speed | m/s | 2 | q/1000/area
out pv | Velocity pressure | Pa | 1 | rho*v^2/2
out inwg | Loss, in inches of water | in. w.g. | 3 | dp/249.089
out friction | Friction factor | | 4 | f
warn rate>1.5 | Over 1.5 Pa per metre. Fine for a short run, but expensive in fan power on a long one.
warn v>10 | Over 10 m/s. Expect noise unless the duct is away from rooms.
method: Area and hydraulic diameter come from the shape: Dh = 2WH / (W + H) for a rectangle.
method: Re = density x speed x Dh / viscosity, then the friction factor from Colebrook (64/Re when Re is under 2,300).
method: Loss = f x (length / Dh) x density x speed^2 / 2.
assume: Dry air. No fittings: add them in the next calculator.
```

```tool duct-fittings
title: Loss in fittings
intro: Each fitting loses a multiple (C) of the velocity pressure. The C values here are typical starting points; use the fitting maker's or duct manual's figures when you have them.
in v | Air speed at the fittings | m/s | 6 | 0.5..30
in n1 | Smooth-radius elbows | pcs | 3 | 0..100
in c1 | C for each smooth elbow | | 0.25 | 0..5
in n2 | Square elbows without vanes | pcs | 0 | 0..100
in c2 | C for each square elbow | | 1.2 | 0..5
in n3 | Branch take-offs | pcs | 1 | 0..100
in c3 | C for each take-off | | 0.8 | 0..5
in c4 | Total C of anything else | | 0.5 | 0..100 | Dampers, reducers, entries, exits
in t | Air temperature | °C | 20 | -10..60
in z | Height above sea level | m | 0 | 0..4000
out dp* | Loss in the fittings | Pa | 1 | (n1*c1+n2*c2+n3*c3+c4)*rhodry(t,z)*v^2/2
out csum | Total C | | 2 | n1*c1+n2*c2+n3*c3+c4
out pv | Velocity pressure | Pa | 1 | rhodry(t,z)*v^2/2
warn n2>0 | A square elbow without vanes loses several times more than a smooth one. Turning vanes or a radius elbow usually pays back.
method: Loss = (sum of all C) x density x speed^2 / 2.
assume: All fittings see the same speed. Run it again for sections at a different speed and add the results.
```

```tool fan-pressure
title: Fan pressure and motor
intro: Add up the path that needs the most pressure, from the outside air or return grille to the farthest room.
in q | Fan airflow | L/s | 2000 | 5..200000
in sup | Supply duct, straight and fittings | Pa | 120 | 0..5000
in ret | Return duct, straight and fittings | Pa | 60 | 0..5000
in filter | Filter, when dirty | Pa | 150 | 0..2000 | Use the change-out pressure, not the clean one
in coil | Coil, when wet | Pa | 100 | 0..2000
in dev | Dampers, louvres and grilles | Pa | 60 | 0..2000
in margin | Safety margin | % | 10 | 0..50
in fe | Fan efficiency | % | 60 | 5..90
in me | Motor and drive efficiency | % | 88 | 20..98
in hours | Running hours a year | h | 3000 | 0..8784
in price | Electricity price | PHP/kWh | 12 | 0..100
out total* | Fan total pressure | Pa | 0 | (sup+ret+filter+coil+dev)*(1+margin/100)
out inwg | In inches of water | in. w.g. | 2 | total/249.089
out shaft | Power at the fan shaft | kW | 2 | q/1000*total/1000/(fe/100)
out motorkw | Next motor size, with 15% spare | kW | 2 | motor(shaft*1.15)
out sfp | Electricity per airflow | W per L/s | 2 | shaft/(me/100)*1000/q
out kwh | Electricity a year | kWh | 0 | shaft/(me/100)*hours
out cost | Cost a year | PHP | 0 | kwh*price
warn margin>20 | A margin over 20% usually means an oversized fan that is throttled for life.
method: Total pressure = sum of the losses on the worst path, plus the margin.
method: Shaft power = airflow x pressure / fan efficiency. The motor is the next standard size above that plus 15%.
assume: One duty point at full airflow. A fan with speed control uses far less at part load.
```
