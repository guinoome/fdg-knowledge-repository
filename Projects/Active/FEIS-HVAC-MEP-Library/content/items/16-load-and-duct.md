---
id: load-and-duct
number: 16
kind: calculator
version: 1
title: Cooling Load and Air Properties
summary: Estimate a room's cooling load and supply air, mix outdoor and return air, size a coil, and look up air properties.
source: SRC-FDG-METHOD | Steady heat balance with moist-air properties
source: SRC-EPLUS-PSY | Saturation pressure over liquid water
source: SRC-UFC-341001 | 2-4.3.1, indoor design conditions; 2-12.1, no hidden safety factors
related: cooling-load duct-pressure-loss ahu-selection vrf-workbook
---
## What this is good for
Use it for a first estimate and to check whether a quotation makes sense. A final design needs an hour-by-hour calculation, because walls store heat and the sun moves.

```tool room-load
title: Room cooling load
in farea | Floor area | m² | 60 | 1..20000
in wall | Outside wall area, less windows | m² | 30 | 0..20000
in uw | Wall U-value | W/m²·K | 2.2 | 0.1..7 | Plastered 150 mm hollow block is about 2 to 3
in dtw | Extra wall temperature from sun | K | 6 | 0..30
in roof | Roof area above the room | m² | 0 | 0..20000 | Enter 0 when another cooled floor is above
in ur | Roof U-value | W/m²·K | 0.6 | 0.1..7
in dtr | Extra roof temperature from sun | K | 18 | 0..45
in glass | Window area | m² | 10 | 0..5000
in ug | Window U-value | W/m²·K | 5.7 | 0.5..7 | Single clear glass is about 5.7
in shgc | Share of sun passing the glass | 0 to 1 | 0.6 | 0..1 | SHGC on the glass label, less for blinds and shade
in sun | Sun on the window at the peak | W/m² | 400 | 0..1100 | West glass in the afternoon is often the worst
in people | People | people | 8 | 0..10000
in ps | Sensible heat per person | W | 75 | 30..300
in pl | Latent heat per person | W | 55 | 10..500
in light | Lighting | W/m² | 8 | 0..100
in equip | Equipment, average running | W | 1200 | 0..1000000
in oa | Outdoor air and leaks | L/s | 80 | 0..100000
in to | Outdoor temperature | °C | 34 | 15..50
in rho_o | Outdoor humidity | % | 60 | 5..100
in ti | Room temperature | °C | 24 | 16..32
in rhi | Room humidity | % | 55 | 20..80
in dts | Supply air below room temperature | K | 11 | 4..20
in z | Height above sea level | m | 0 | 0..4000
let p = patm(z)
let wo = humrat(to,rho_o,p)
let wi = humrat(ti,rhi,p)
let mdot = oa/1000/vol(to,wo,p)
let qenv = (wall*uw*(to-ti+dtw)+roof*ur*(to-ti+dtr)+glass*ug*(to-ti))/1000
let qsun = glass*shgc*sun/1000
let qint = (people*ps+farea*light+equip)/1000
let oasens = mdot*(1.006+1.86*wo)*(to-ti)
let oalat = mdot*2501*(wo-wi)
out total* | Total cooling load | kW | 1 | roomsens+people*pl/1000+oasens+oalat
out tr | Total cooling load | TR | 2 | total/3.516853
out btuh | Total cooling load | Btu/h | 0 | total*3412.142
out roomsens | Room sensible load | kW | 1 | qenv+qsun+qint
out latent | Latent load, people and outdoor air | kW | 1 | people*pl/1000+oalat
out fresh | Part due to outdoor air | kW | 1 | oasens+oalat
out shr | Sensible share of the total | % | 0 | (roomsens+oasens)/total*100
out supply | Supply air for the room | L/s | 0 | roomsens/(1.006+1.86*wi)/dts*vol(ti-dts,wi,p)*1000
out density | Floor area for each ton | m²/TR | 0 | farea/tr
warn density<10 | Under 10 m² per ton. Right for kitchens or data rooms, but check the inputs for an office or home.
warn density>40 | Over 40 m² per ton. Unusually light for a hot, humid climate. Check sun, outdoor air and equipment.
warn fresh>total*0.5 | Outdoor air is over half the load. Check the flow, and consider heat recovery or a separate outdoor-air unit.
method: Walls, roof and glass: area x U x temperature difference, with extra degrees for sun on the wall and roof.
method: Sun through glass: area x SHGC x sun. People, lights and equipment are added directly.
method: Outdoor air: dry air flow x the difference in temperature and in humidity ratio.
method: Supply air = room sensible load / (air heat capacity x supply temperature difference).
assume: Steady state at one hour. No safety margin is hidden inside: decide on one openly.
```

```tool supply-air
title: Supply airflow
in sens | Room sensible load | kW | 10 | 0.05..10000
in tr | Room temperature | °C | 24 | 10..35
in ts | Supply air temperature | °C | 13 | 5..30
in z | Height above sea level | m | 0 | 0..4000
out ls* | Supply airflow | L/s | 0 | if(tr>ts,sens/(1.006+1.86*0.0093)/(tr-ts)*vol(ts,0.0093,patm(z))*1000,none)
out cfm | Supply airflow | CFM | 0 | ls*2.118880
out m3h | Supply airflow | m³/h | 0 | ls*3.6
stop tr<=ts | Supply air must be cooler than the room.
warn tr-ts>12 | Over 12 K below room temperature. Check for cold draughts and sweating diffusers.
method: Airflow = sensible load / (air density x heat capacity x temperature difference), with moist air at the supply condition.
```

```tool mix-and-coil
title: Mixed air and cooling coil
in qo | Outdoor air | L/s | 400 | 0..200000
in to | Outdoor temperature | °C | 34 | 1..50
in rho_o | Outdoor humidity | % | 60 | 1..100
in qr | Return air | L/s | 1600 | 0..200000
in tr | Return temperature | °C | 25 | 1..45
in rhr | Return humidity | % | 55 | 1..100
in tl | Air leaving the coil | °C | 13 | 2..30
in rhl | Humidity leaving the coil | % | 95 | 50..100
in z | Height above sea level | m | 0 | 0..4000
let p = patm(z)
let wo = humrat(to,rho_o,p)
let wr = humrat(tr,rhr,p)
let mo = qo/1000/vol(to,wo,p)
let mr = qr/1000/vol(tr,wr,p)
let hm = (mo*enth(to,wo)+mr*enth(tr,wr))/(mo+mr)
let wm = (mo*wo+mr*wr)/(mo+mr)
let wl = min(wm,humrat(tl,rhl,p))
let hl = enth(tl,wl)
out coil* | Total coil load | kW | 1 | (mo+mr)*(hm-hl-(wm-wl)*4.186*tl)
out tons | Total coil load | TR | 2 | coil/3.516853
out sens | Sensible coil load | kW | 1 | (mo+mr)*(1.006+1.86*wl)*(tm-tl)
out share | Sensible share | % | 0 | sens/coil*100
out tm | Mixed air temperature | °C | 1 | (hm-2501*wm)/(1.006+1.86*wm)
out wmix | Mixed air humidity ratio | g/kg | 1 | wm*1000
out water | Water drained from the coil | L/h | 1 | (mo+mr)*(wm-wl)*3600
stop tl>=tm | The air leaving the coil must be cooler than the mixed air.
method: The two streams are mixed by dry air mass. Coil load = air mass x drop in enthalpy, less the heat left in the drained water.
```

```tool air-properties
title: Air properties
intro: The numbers you would read from a psychrometric chart.
in t | Dry-bulb temperature | °C | 24 | 1..60
in rh | Relative humidity | % | 55 | 1..100
in z | Height above sea level | m | 0 | 0..4000
let p = patm(z)
let w = humrat(t,rh,p)
out dew* | Dew point | °C | 1 | solve(x,-20,t+0.001,psat(x)-rh/100*psat(t))
out wet | Wet-bulb temperature | °C | 1 | solve(x,-10,t+0.001,((2501-2.326*x)*humrat(x,100,p)-1.006*(t-x))/(2501+1.86*t-4.186*x)-w)
out gkg | Humidity ratio | g/kg | 2 | w*1000
out h | Enthalpy | kJ/kg | 1 | enth(t,w)
out v | Specific volume | m³/kg | 3 | vol(t,w,p)
out rho | Density | kg/m³ | 3 | (1+w)/vol(t,w,p)
method: Vapour pressure comes from the saturation curve and the relative humidity; the rest follows from the gas laws and an energy balance.
assume: Results below 0 °C are approximate, because the curve is for liquid water.
```
