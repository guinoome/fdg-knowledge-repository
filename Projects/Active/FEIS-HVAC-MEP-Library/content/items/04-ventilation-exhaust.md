---
id: ventilation-exhaust
number: 4
kind: guide
version: 1
title: Ventilation and Exhaust Design
summary: Choose airflow for people, heat, fumes and moisture, and make sure replacement air can get in.
source: SRC-FDG-METHOD | Air change, heat and dilution balances; the numbers in the examples are recalculated by the builder
source: SRC-NISTIR-5132 | Pressure differences and flow through openings
related: stair-pressurization duct-design pool-dehumidification duct-pressure-loss
---
## Why we ventilate
Ventilation does one or more of four jobs: bring fresh air to people, carry away heat, remove fumes or odours, and control moisture. Decide which job governs, because each has its own calculation. When there are several, the largest airflow usually wins.
> The building and health codes in force set minimum rates for many rooms. Look up the current text for your project. This guide shows how to calculate, not what the law requires.

## Method 1: Air changes
= Airflow (L/s) = room volume (m³) x air changes per hour / 3.6
Quick, and useful for toilets, stores and plant rooms. It ignores what is really happening in the room, so use it as a check when heat or fumes are high.
```example Store room
Room 8 m x 5 m x 3 m = 120 m³
At 6 air changes an hour: 120 x 6 / 3.6 = 200 L/s
That is 720 m³ an hour, or 424 CFM
check: 8*5*3 = 120
check: 120*6/3.6 = 200
check: 200*3.6 = 720
check: 200*2.118880 = 424
```

## Method 2: Removing heat
= Airflow (L/s) = heat (kW) x 1,000 / (1.2 x allowed temperature rise in K)
Outdoor air can never cool a room below the outdoor temperature. If the outdoor air is 34 °C and the equipment is limited to 40 °C, you have only 6 K to work with.
```example Electrical room
Heat from equipment 5 kW, allowed rise 6 K
Airflow = 5 x 1000 / (1.2 x 6) = 694 L/s
check: 5*1000/(1.2*6) = 694
```

## Method 3: Diluting a gas or fume
= Airflow (L/s) = gas released (L/s) x 1,000,000 / (limit - level outdoors, both in ppm)
Use the limit set by the health authority, and add a mixing factor of 2 or more when the fresh air does not sweep the whole room.
!> Dilution is not suitable for highly toxic, flammable or dusty work. Capture the fume at its source and get specialist advice.

## Method 4: Catching it at the source
A hood close to the source needs far less air than flushing the whole room.
= Airflow (m³/s) = capture speed x (10 x distance^2 + opening area)
This is for a plain opening in free air. Doubling the distance to the source needs almost four times the air, so bring the hood close.
```example Small fume hood
Opening 0.3 m x 0.3 m = 0.09 m², source 0.3 m away, capture speed 0.5 m/s
Airflow = 0.5 x (10 x 0.09 + 0.09) = 0.495 m³/s, or 495 L/s
At 0.15 m away: 0.5 x (10 x 0.0225 + 0.09) = 0.158 m³/s, or 158 L/s
check: 0.3*0.3 = 0.09
check: 0.5*(10*0.3^2+0.09) = 0.495
check: 0.5*(10*0.3^2+0.09)*1000 = 495
check: 0.5*(10*0.15^2+0.09)*1000 = 158
```

## Replacement air
A fan cannot pull out air that cannot get in. Without a planned path, doors become hard to open, fans deliver less, and fumes or sewer gas may be drawn into rooms.
- Supply 80 to 90% of the exhaust from a clean source for rooms that must stay under slight negative pressure, such as toilets and kitchens.
- Size door grilles and louvres by their free area, not their face area.
- Keep outdoor air intakes away from exhaust outlets, cooling towers, parking and garbage areas.

## Toilets and wet rooms
- Exhaust to outdoors and never into the ceiling space.
- Keep them at lower pressure than the corridor, so odour stays inside.
- Join several toilets to one duct only with a way to stop air flowing back between rooms.
- Slope and drain ducts that carry moist air.

## Kitchens
Grease makes kitchen exhaust a fire risk.
- Use a hood with grease filters over all cooking equipment. The hood should overhang the equipment on every open side.
- Use welded grease duct with cleaning doors. Keep it apart from every other system.
- Provide make-up air near the hood, but not so fast that it blows the smoke out.
- Coordinate the fire suppression system, gas shut-off and fan controls.

## Parking areas
Vehicle exhaust contains carbon monoxide, which has no smell. Size the system from the code in force, spread the exhaust points so that no corner is still, and use gas sensors to control the fans. Sensors save much energy, but they need regular calibration.

## Smoke control
Ordinary ventilation is not smoke control. Stair pressurization, smoke exhaust and fire dampers are life-safety systems with their own rules, power supply and tests. See the stairwell pressurization calculator for a first estimate only.

## Choosing the fan
| Type | Good for |
| --- | --- |
| Propeller | Large airflow through a wall, almost no pressure |
| Tube or vane axial | Straight duct runs, medium pressure |
| Forward-curved centrifugal | Small, quiet, low-pressure units |
| Backward-curved centrifugal | Higher pressure, good efficiency |
| Spark-resistant type | Flammable vapour, with specialist advice |
Pick a duty point near the best efficiency on the maker's curve and away from the unstable part. Then check noise at the nearest room and at the neighbour's boundary.

## Check on site
1. Fan turns the right way and draws no more than its rated current.
2. Measure the airflow at every grille and add up the total.
3. Use a smoke pencil to see that air moves from clean rooms toward dirty ones.
4. Try all doors with the fans on.
5. Record the results and the fan settings.
