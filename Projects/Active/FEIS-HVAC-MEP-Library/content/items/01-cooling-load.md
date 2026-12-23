---
id: cooling-load
number: 1
kind: guide
version: 1
title: Cooling Load Design
summary: Find how much heat a room gains at its worst hour, step by step, and turn that into tons and airflow.
source: SRC-FDG-METHOD | Steady heat balance; the numbers in the example are recalculated by the builder
source: SRC-UFC-341001 | 2-4.3.1, indoor conditions; 2-12.1, sizing without hidden margins
source: SRC-EPLUS-PSY | Moist-air properties
related: load-and-duct duct-design ahu-selection vrf-engineering
---
## What a cooling load is
The cooling load is the heat you must remove each second to hold a room at the temperature and humidity you want. It comes in two kinds. Sensible heat raises the temperature. Latent heat is carried by water vapour and raises the humidity.
The load is not the same as the size of the machine. The machine must cover the load at the design hour, at your site's outdoor temperature, after its own losses.
| Source | Sensible | Latent |
| --- | --- | --- |
| Walls, roof, glass | Yes | No |
| Sun through glass | Yes | No |
| Lights and equipment | Yes | Only cooking, steam and similar |
| People | Yes | Yes |
| Outdoor air and leaks | Yes | Yes |

## What to collect first
- Floor plan with north marked, ceiling height, and what is above, below and beside each room.
- Wall, roof and glass types, window sizes, and any shade from canopies or nearby buildings.
- Number of people, what they do, and the hours the room is used.
- Lighting load and a list of equipment, with the real running load and not only the nameplate.
- Outdoor air needed by the code in force.
- Outdoor design temperature and humidity for your city, from published weather data.

## Choose the design conditions
For ordinary comfort cooling, 24 to 26 °C and 50 to 60% humidity is a common target. One published US military standard uses 25.6 °C dry bulb and 14.4 °C dew point, which is about 50% humidity.
Every extra degree of cooling makes the load bigger. Agree the target with the owner in writing before you calculate.
> In a hot, humid climate, humidity is half of the job. A unit that is too big cools the air quickly, stops, and leaves the room cold and damp.

## Heat through walls, roof and glass
= Heat (W) = area (m²) x U-value (W/m²·K) x temperature difference (K)
A low U-value means good insulation. For surfaces in the sun, add extra degrees to the outdoor temperature, because the surface gets hotter than the air. Dark roofs need the largest addition.
| Construction | U-value, about |
| --- | --- |
| Single clear glass | 5.7 |
| 150 mm hollow block, plastered | 2 to 3 |
| Bare metal roof | 6 to 7 |
| Metal roof with 50 mm insulation | 0.6 to 0.8 |
> These are typical values for a first estimate. Work out the real U-value from the layers in the drawings.

## Sun through glass
= Heat (W) = glass area (m²) x SHGC x sun on the glass (W/m²)
SHGC is the share of the sun's heat that gets in. Clear glass is about 0.8, and good coated glass can be 0.3 or less. West glass usually peaks in mid-afternoon, at the same time as the outdoor temperature, so it often decides the size of the unit. Shade on the outside works much better than a curtain on the inside.

## People, lights and equipment
- A person at light office work gives off about 75 W sensible and 55 W latent. Hard work or exercise can be several times more.
- Lights: use the actual watts. Modern LED offices are often 5 to 10 W/m².
- Equipment: use the average running watts. Computers rarely draw their nameplate.
- Kitchens, laundries and server rooms need their own equipment list.

## Outdoor air
Outdoor air must be cooled and dried. In our climate the drying part is usually larger than the cooling part.
= Sensible (kW) = dry air flow (kg/s) x 1.02 x (outdoor °C - room °C)
= Latent (kW) = dry air flow (kg/s) x 2,501 x (outdoor humidity ratio - room humidity ratio)
Air leaking through doors and gaps does the same thing. Count it, or stop it by keeping the building at a slight positive pressure.

## Worked example: a small office
A 40 m² office has 24 m² of sunny block wall and 6 m² of west glass, with 5 people. Outdoors it is 34 °C at 60% humidity. The room is kept at 24 °C and 55%. Another cooled floor is above.
```example Load at 3 p.m.
Wall: 24 m² x 2.5 x (34 + 6 - 24) = 960 W
Glass, by temperature: 6 x 5.7 x 10 = 342 W
Glass, by sun: 6 x 0.6 x 400 = 1440 W
People, sensible: 5 x 75 = 375 W
Lights: 40 x 8 = 320 W
Equipment = 800 W
Room sensible load = 4237 W
People, latent: 5 x 55 = 275 W
Outdoor air, 50 L/s: sensible 0.58 kW, latent 1.39 kW
Total = 6.48 kW, or 1.84 tons
Supply air at 13 °C = 310 L/s
check: 24*2.5*(34+6-24) = 960
check: 6*5.7*10 = 342
check: 6*0.6*400 = 1440
check: 5*75 = 375
check: 40*8 = 320
check: 960+342+1440+375+320+800 = 4237
check: 5*55 = 275
check: 0.05/vol(34,humrat(34,60,101.325),101.325)*(1.006+1.86*humrat(34,60,101.325))*10 = 0.58
check: 0.05/vol(34,humrat(34,60,101.325),101.325)*2501*(humrat(34,60,101.325)-humrat(24,55,101.325)) = 1.39
check: 4.237+0.275+0.58+1.39 = 6.48
check: 6.48/3.516853 = 1.84
check: 4.237/(1.006+1.86*humrat(24,55,101.325))/11*vol(13,humrat(24,55,101.325),101.325)*1000 = 310
```
Notice that the outdoor air alone is about a third of the total.

## Room, zone and building peaks
Rooms do not all peak together. An east room peaks in the morning and a west room in the afternoon.
- Size the room airflow and room unit for the room's own peak.
- Size an air handler for the highest total of its rooms at the same hour.
- Size the chiller or central plant for the building's highest total, called the block load.
Adding all the room peaks together makes the plant too big.

## Common mistakes
- Using a rule of thumb, such as so many square metres per ton, as the final answer.
- Adding a margin at every step until the unit is far too big.
- Using the nameplate watts of every machine as if all ran at once.
- Forgetting the roof, or the hot room next door.
- Choosing a unit by its rated capacity without correcting it for the site's outdoor temperature.

## Before you issue it
1. Check the areas against the drawings once more.
2. Compare the result with similar buildings. A big difference needs a reason.
3. List every assumption and who confirmed it.
4. Show any margin as its own line.
5. Have the licensed engineer responsible review and sign the design.
