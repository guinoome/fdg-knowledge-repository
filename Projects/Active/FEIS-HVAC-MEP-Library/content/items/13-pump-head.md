---
id: pump-head
number: 13
kind: calculator
version: 1
title: Pump Head and Pipe Sizing
summary: Size a pipe, find its friction, total the pump head for closed and open systems, and check power, speed changes and suction.
source: SRC-FDG-METHOD | Darcy-Weisbach with the Colebrook friction factor
source: SRC-FEMP-OM3 | 9.9, affinity laws and cavitation signs
source: SRC-OSX-UP1 | 14.5 to 14.7, Bernoulli's equation and viscosity
related: pipe-design chilled-water maintenance-checklists
---
## Closed or open?
In a closed loop, such as chilled water, the water that goes up also comes down. The pump only fights friction, so do not add the building height. In an open system, such as a cooling tower or a roof tank, add the height the water is really lifted.

```tool pipe-size
title: Size a pipe
in q | Water flow | L/s | 5 | 0.01..2000
in vmax | Highest speed allowed | m/s | 1.5 | 0.3..5 | Lower for small pipes and occupied areas
in rmax | Highest friction loss | m per 100 m | 4 | 0.2..30
in rough | Inside roughness | mm | 0.045 | 0.0015..3 | New steel about 0.045; copper and plastic about 0.0015; galvanized about 0.15
in t | Water temperature | °C | 10 | 1..95
let rho = rhowat(t)
let mu = muwat(t)
let dfric = solve(d,0.004,3,fric(rho*(q/1000/(pi*d^2/4))*d/mu,rough/1000/d)/d*(q/1000/(pi*d^2/4))^2/2/9.80665*100-rmax)*1000
let dvel = sqrt(4*q/1000/vmax/pi)*1000
out need* | Inside diameter needed | mm | 1 | max(dfric,dvel)
out steel | Schedule 40 steel, nominal size | DN | 0 | if(need<=15.8,15,if(need<=20.9,20,if(need<=26.6,25,if(need<=35.1,32,if(need<=40.9,40,if(need<=52.5,50,if(need<=62.7,65,if(need<=77.9,80,if(need<=102.3,100,if(need<=128.2,125,if(need<=154.1,150,if(need<=202.7,200,if(need<=254.5,250,if(need<=303.2,300,none))))))))))))))
out byspeed | Size set by speed | mm | 1 | dvel
out byfriction | Size set by friction | mm | 1 | dfric
warn need>303.2 | Larger than DN300. Pick the size from the pipe maker's table.
method: Two diameters are found: one that keeps the speed at your limit, and one whose friction equals your limit. The larger one governs.
assume: Clean water, full pipe. For glycol mixtures use the supplier's density and viscosity instead.
```

```tool pipe-friction
title: Friction in a pipe
in q | Water flow | L/s | 5 | 0.001..5000
in d | Inside diameter | mm | 62.7 | 5..3000 | Schedule 40 steel: DN25 26.6, DN50 52.5, DN65 62.7, DN80 77.9, DN100 102.3, DN150 154.1
in len | Pipe length | m | 100 | 0.1..100000
in rough | Inside roughness | mm | 0.045 | 0.0015..3 | New steel about 0.045; copper and plastic about 0.0015; galvanized about 0.15
in t | Water temperature | °C | 10 | 1..95
let rho = rhowat(t)
out head* | Head lost | m | 2 | fric(re,rough/d)*len/(d/1000)*v^2/2/9.80665
out kpa | Pressure lost | kPa | 1 | rho*9.80665*head/1000
out per100 | Loss per 100 m | m | 2 | head/len*100
out v | Water speed | m/s | 2 | q/1000/(pi*(d/1000)^2/4)
out re | Reynolds number | | 0 | rho*v*(d/1000)/muwat(t)
warn v>2.5 | Over 2.5 m/s. Check noise, erosion and water hammer.
warn v<0.3 | Under 0.3 m/s. Air and dirt may settle in the pipe.
warn and(re>2300,re<4000) | The flow is between smooth and turbulent, so this loss is uncertain.
method: Speed = flow / area. Re = density x speed x diameter / viscosity.
method: Head lost = f x (length / diameter) x speed^2 / 2g, with f from Colebrook (64/Re when Re is under 2,300).
```

```tool head-closed
title: Pump head, closed loop
intro: For chilled and hot water loops. Follow the circuit that needs the most head, out and back.
in len | Pipe length, out and back | m | 240 | 1..20000
in rate | Friction loss | m per 100 m | 3 | 0.1..30
in fit | Allowance for fittings | % | 40 | 0..200 | Or count the fittings and enter the exact share
in chiller | Chiller or boiler | kPa | 50 | 0..500
in coil | Cooling coil | kPa | 30 | 0..500
in valve | Control valve | kPa | 35 | 0..500
in other | Strainer, balancing and other | kPa | 20 | 0..500
in margin | Safety margin | % | 10 | 0..50
out head* | Pump head | m | 1 | (len*rate/100*(1+fit/100)+(chiller+coil+valve+other)/9.80665)*(1+margin/100)
out kpa | Pump head | kPa | 0 | head*9.80665
out ft | Pump head | ft | 0 | head/0.3048
out pipes | Part due to pipe and fittings | m | 1 | len*rate/100*(1+fit/100)
warn margin>15 | A large margin often ends as an oversized pump that is throttled for life.
method: Head = pipe friction x (1 + fittings) + equipment losses, plus the margin. Building height is left out on purpose.
assume: Water of 1,000 kg/m³, so 1 m of head is 9.81 kPa.
```

```tool head-open
title: Pump head, open system
intro: For transfer pumps, roof tanks and cooling tower circuits.
in lift | Height the water is lifted | m | 20 | -50..500 | From the lowest water level to the highest outlet
in fric_m | Friction in pipes and fittings | m | 6 | 0..500
in equip | Equipment losses | kPa | 0 | 0..1000 | For example, the condenser
in press | Pressure needed at the outlet | kPa | 50 | 0..2000
in margin | Margin on friction and equipment | % | 10 | 0..50
out head* | Pump head | m | 1 | lift+press/9.80665+(fric_m+equip/9.80665)*(1+margin/100)
out kpa | Pump head | kPa | 0 | head*9.80665
out ft | Pump head | ft | 0 | head/0.3048
method: Head = lift + outlet pressure + friction and equipment losses with the margin.
assume: Water of 1,000 kg/m³. The small speed head is ignored.
```

```tool pump-power
title: Pump power and running cost
in q | Water flow | L/s | 20 | 0.01..5000
in head | Pump head | m | 25 | 0.1..1000
in pe | Pump efficiency | % | 70 | 5..92 | Read it from the pump curve at this duty
in me | Motor efficiency | % | 90 | 20..98
in hours | Running hours a year | h | 3000 | 0..8784
in price | Electricity price | PHP/kWh | 12 | 0..100
out shaft* | Power at the pump shaft | kW | 2 | 9.80665*q*head/1000/(pe/100)
out hyd | Useful water power | kW | 2 | 9.80665*q*head/1000
out motorkw | Next motor size, with 15% spare | kW | 2 | motor(shaft*1.15)
out kwh | Electricity a year | kWh | 0 | shaft/(me/100)*hours
out cost | Cost a year | PHP | 0 | kwh*price
method: Water power (kW) = 9.81 x flow (L/s) x head (m) / 1,000. Divide by pump efficiency for the shaft power.
assume: Water of 1,000 kg/m³, one steady duty.
```

```tool affinity
title: Change of speed
intro: What happens to flow, head and power when a pump or fan runs at another speed.
in s1 | Present speed | rpm | 1450 | 1..20000
in s2 | New speed | rpm | 1160 | 1..20000
in q1 | Present flow | L/s | 20 | 0.001..200000
in h1 | Present head or pressure | m or Pa | 25 | 0.001..100000
in p1 | Present shaft power | kW | 7 | 0.001..10000
out p2* | New shaft power | kW | 2 | p1*(s2/s1)^3
out q2 | New flow | L/s | 2 | q1*(s2/s1)
out h2 | New head or pressure | m or Pa | 2 | h1*(s2/s1)^2
out saving | Power saved | % | 0 | (1-(s2/s1)^3)*100
warn s2>s1 | Running faster raises power with the cube of the speed. Check the motor and the maker's speed limit first.
method: Flow follows speed, head follows speed squared, and power follows speed cubed.
assume: The same machine on a system with friction only. With a fixed lift, the real saving is smaller.
```

```tool npsh
title: Suction check (NPSH)
intro: Checks that water will not boil in the pump inlet, which damages the impeller.
in z | Height above sea level | m | 0 | 0..4000
in t | Water temperature | °C | 32 | 1..95
in level | Water level above the pump | m | 2 | -9..100 | Use a minus sign when the pump lifts water from below
in loss | Friction in the suction pipe | m | 0.5 | 0..20
in need | NPSH the pump requires | m | 3 | 0.1..30 | From the pump curve at your flow
in margin | Margin wanted | m | 0.6 | 0..10
let rho = rhowat(t)
out avail* | NPSH available | m | 2 | (patm(z)-psat(t))*1000/(rho*9.80665)+level-loss
out spare | Above what the pump requires | m | 2 | avail-need
stop avail<need | Not enough. The pump would cavitate. Raise the water level, cool the water, or cut the suction loss.
warn and(avail>=need,avail<need+margin) | It works on paper, but with less margin than you asked for.
method: NPSH available = (air pressure - vapour pressure) / (density x g) + water level - suction friction.
assume: The supply tank is open to the air.
```
