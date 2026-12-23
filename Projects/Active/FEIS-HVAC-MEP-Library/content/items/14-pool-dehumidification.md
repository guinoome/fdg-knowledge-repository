---
id: pool-dehumidification
number: 14
kind: calculator
version: 1
title: Indoor Pool Dehumidification
summary: Estimate how fast an indoor pool evaporates and how much moisture the equipment must remove.
source: SRC-EPLUS-POOL | Evaporation, equation and typical activity factors
source: SRC-EPLUS-PSY | Saturation pressure over liquid water
related: ventilation-exhaust load-and-duct
---
## What drives it
A pool gives off water whenever the vapour pressure at its surface is higher than in the room air. Warmer water, drier air and more splashing all raise it. Keeping the air a degree or two warmer than the water holds evaporation down.

```tool pool-evaporation
title: Pool evaporation
in area | Pool water area | m² | 100 | 0.5..5000
choice af | Type of pool | Public or school=1 ; Hotel=0.8 ; Condominium, fitness, therapy or competition=0.65 ; Recreational or elderly swimmers=0.5 ; Whirlpool or spa=1 ; Custom=0
in custom | Activity factor | | 1 | 0..3 | | af==0
in tw | Water temperature | °C | 28 | 5..45
in ta | Room air temperature | °C | 30 | 5..45
in rh | Room relative humidity | % | 60 | 10..95
let factor = if(af==0,custom,af)
let pw = psat(tw)
let pa = rh/100*psat(ta)
out evap* | Water evaporated | kg/h | 1 | max(0,0.144178*area*factor*(pw-pa))
out day | In a day at this rate | L/day | 0 | evap*24
out latent | Latent heat | kW | 1 | evap*(2501-2.326*tw)/3600
out dew | Room dew point | °C | 1 | solve(x,0.01,60,psat(x)-pa)
warn ta<tw | The air is cooler than the water. Evaporation rises and swimmers feel cold.
warn rh>65 | Over 65% humidity. Condensation and corrosion become likely on cool surfaces.
warn pw<=pa | The air is so humid that no water evaporates.
method: Evaporation = 0.1 x area (ft²) x activity factor x (vapour pressure at the water - vapour pressure in the air, in. Hg), in lb/h.
method: The calculator uses the same equation in metric units, where 0.1 becomes 0.1442.
assume: Normal room air movement over the water, no pool cover.
```

```tool pool-dehumidifier
title: Dehumidifier capacity
intro: Adds the moisture carried by outdoor air, which in our climate usually makes the job bigger.
in evap | Pool evaporation | kg/h | 17 | 0..5000 | From the calculator above
in people | Spectators | people | 0 | 0..5000
in each | Moisture per spectator | kg/h | 0.06 | 0..0.5
in oa | Outdoor air | L/s | 150 | 0..50000
in to | Outdoor temperature | °C | 33 | 1..50
in rho_o | Outdoor humidity | % | 65 | 1..100
in ta | Room air temperature | °C | 30 | 5..45
in rh | Room relative humidity | % | 60 | 10..95
in z | Height above sea level | m | 0 | 0..4000
in margin | Margin | % | 15 | 0..100
let p = patm(z)
let wo = humrat(to,rho_o,p)
let wi = humrat(ta,rh,p)
out load* | Moisture to remove | kg/h | 1 | max(0,(evap+people*each+air)*(1+margin/100))
out day | Dehumidifier rating | L/day | 0 | load*24
out air | Moisture brought in by outdoor air | kg/h | 1 | oa/1000/vol(to,wo,p)*3600*(wo-wi)
out diff | Outdoor minus room humidity ratio | g/kg | 1 | (wo-wi)*1000
warn air<0 | The outdoor air is drier than the room, so it helps to remove moisture.
method: Outdoor air moisture = dry air flow x (outdoor humidity ratio - room humidity ratio).
method: Load = pool evaporation + spectators + outdoor air, plus the margin.
assume: Ask the maker for the rating at your room temperature and humidity; catalogue ratings are often at another condition.
```
