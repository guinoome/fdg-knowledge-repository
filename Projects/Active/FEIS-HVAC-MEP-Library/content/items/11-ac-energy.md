---
id: ac-energy
number: 11
kind: guide
version: 1
title: AC Energy and Money Saving
summary: Find where the money goes and cut the electricity bill, starting with the actions that cost nothing.
source: SRC-FDG-METHOD | Energy arithmetic; the numbers in the examples are recalculated by the builder
source: SRC-FEMP-OM3 | 9.4, chillers; 9.8, fans; 9.9, affinity laws
related: cooling-load maintenance-checklists pump-head chilled-water
---
## Where the money goes
An air conditioner's bill depends on four things: how much heat gets in, how efficient the unit is, how long it runs, and the price of electricity. You can act on the first three.
= Energy (kWh) = average cooling (kW) / efficiency (COP) x hours
```example One room unit
Average cooling 2.5 kW, COP 3.2: draws 0.78 kW
8 hours a day for 30 days = 187.5 kWh
At 12 pesos per kWh = 2250 pesos a month
The same cooling at COP 4.5 = 133.3 kWh, or 1600 pesos
Saving 650 pesos a month
check: 2.5/3.2 = 0.78
check: 2.5/3.2*8*30 = 187.5
check: 187.5*12 = 2250
check: 2.5/4.5*8*30 = 133.3
check: 2.5/4.5*8*30*12 = 1600
check: 2250-1600 = 650
```
> The price of 12 pesos is only an example. Use the total on your own bill divided by the kWh used.

## Free actions, today
- **Raise the set temperature.** Heat comes through the walls because of the temperature difference. When it is 32 °C outside, moving the set point from 22 to 25 °C cuts that part of the load by 30%.
- **Use a fan with it.** Moving air feels cooler, so you can set the temperature higher.
- **Close doors, windows and gaps.** Warm, wet outdoor air is costly to dry.
- **Shade the glass** before the sun reaches it.
- **Turn it off** when the room is empty. Cooling a warm room again costs less than keeping it cold for hours.
- **Clean the filters.** A blocked filter cuts airflow and makes the coil too cold.
```example Set point and the walls
Outdoor 32 °C. At 22 °C inside the difference is 10 K, at 25 °C it is 7 K
Heat through the walls falls by 30%
check: 32-22 = 10
check: 32-25 = 7
check: (1-7/10)*100 = 30
```

## Low-cost actions
- Seal around doors, windows and pipe openings.
- Put reflective paint or insulation on a hot roof. For rooms under a metal roof this often helps the most.
- Fit timers or occupancy sensors in meeting rooms and hotel rooms.
- Clean indoor and outdoor coils on a schedule.
- Repair duct leaks and missing pipe insulation.
- Replace old lamps with LED. Each watt saved in lighting is also a watt less to cool.

## Buying a new unit
1. Work out the load first. Bigger is not better.
2. Compare the energy label for the same cooling capacity.
3. Choose an inverter type where the unit runs for many hours at part load.
4. Compare the total cost over its life, not only the price.
```example Is the better unit worth it?
It costs 9,000 pesos more and saves 650 pesos a month
Pays back in 13.8 months
Over 10 years it saves 69000 pesos after the extra cost
check: 9000/650 = 13.8
check: 650*120-9000 = 69000
```

## For buildings: fans and pumps
Power follows the cube of the speed. A small cut in speed is a large cut in power.
```example Slower by one fifth
At 80% speed, power is 51% of full
A 15 kW fan running 3,000 hours: 45000 kWh at full speed, 23040 kWh at 80%
check: 0.8^3*100 = 51
check: 15*3000 = 45000
check: 15*3000*0.8^3 = 23040
```
- Put speed control on fans and pumps with changing loads, instead of throttling them with dampers and valves.
- Reset duct pressure and water temperature when the load is low.
- Use the smallest number of pumps and tower fans that does the job.
- Fix valves and dampers that do not close.

## For buildings: chillers
- Raise the chilled water temperature when the load and humidity allow it.
- Keep condenser water as cool as the tower and the chiller maker allow.
- Keep tubes clean. Scale and slime act as insulation.
- Run the most efficient combination of machines for the load.
- Track the power used for each ton of cooling every day. A slow rise is an early warning.

## Controls that waste energy
Look for cooling and reheating at the same time, schedules that were never changed back after an event, sensors that read wrong, outdoor dampers stuck open, and equipment left in manual mode.

## A simple energy check
1. Collect 12 months of bills and draw a graph of kWh.
2. List every large unit with its power and running hours.
3. Multiply, add up, and compare with the bill.
4. Walk through the building at night, and see what is still running.
5. Rank actions by yearly saving divided by cost.
6. Do the free ones this week, and measure again next month.

## Do not save in these ways
- Do not block outdoor air that people need.
- Do not set hospitals, laboratories or food stores outside their required conditions.
- Do not switch off smoke control, exhaust or safety systems.
- Do not top up a leaking unit with refrigerant again and again. Find the leak and repair it.
