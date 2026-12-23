---
id: ahu-selection
number: 9
kind: guide
version: 1
title: AHU Selection and Fault Diagnosis
summary: Choose an air handler that fits the load, then find faults in a sensible order when it misbehaves.
source: SRC-FDG-METHOD | Coil and air balances; the numbers in the examples are recalculated by the builder
source: SRC-FEMP-OM3 | 9.7, air handling systems; 9.8, fans
source: SRC-UFC-341001 | 2-12.1, no safety factors on VAV loads; 603.19, damper types
related: load-and-duct duct-pressure-loss chilled-water maintenance-checklists
---
## What is inside
In the direction of the air: mixing box with outdoor and return dampers, filters, cooling coil, drain pan, fan and motor, then the discharge. Some units add a silencer, heating coil, heat recovery or a second filter bank.
| Arrangement | Means | Remember |
| --- | --- | --- |
| Draw-through | Fan after the coil | Even air over the coil. The drain is under suction and needs a deep trap |
| Blow-through | Fan before the coil | Fan heat is removed by the coil. Needs space to spread the air |

## Information you need
1. Supply airflow and outdoor airflow.
2. Air entering the coil: dry bulb and wet bulb, after mixing.
3. Air leaving the coil: temperature and humidity.
4. Total and sensible cooling.
5. Chilled water temperatures, or the refrigerant type.
6. Pressure needed outside the unit for the ducts.
7. Filter class, noise limit, space, access side and power supply.

## The coil
Take the mixed air condition from the calculator, then ask the maker for a coil that meets both the total and the sensible load.
- Keep the face speed at about 2.0 to 2.5 m/s. Faster air can blow water off the coil into the duct.
- More rows remove more moisture, but add pressure loss.
- Check the water pressure drop, because it affects the pump.
```example Mixed air and coil face
Outdoor air 400 L/s at 34 °C and return air 1,600 L/s at 25 °C
By simple proportion the mix is close to 26.8 °C
Coil face for 2,000 L/s at 2.3 m/s = 0.87 m²
check: (400*34+1600*25)/2000 = 26.8
check: 2/2.3 = 0.87
```

## The fan and motor
- Total pressure = duct system outside + filter when dirty + wet coil + casing and dampers.
- Choose the duty point near the best efficiency on the maker's curve.
- Check the motor at the highest speed it will ever run.
- Speed control is worth having wherever the airflow can change.
> Do not add hidden margin to the airflow, the pressure and the motor at each step. An oversized fan is noisy, wasteful and hard to control.

## Casing, filters and drain
- Look for double-skin panels, thermal breaks where condensation is likely, and low air leakage.
- Put a coarse filter before a fine one, to make the fine one last longer.
- Size the filter bank for low face speed, and fit a gauge across it.
- The drain pan must slope both ways to the outlet and leave no standing water.
```example Trap depth for a draw-through unit
Suction at the drain pan 500 Pa, which holds up 51 mm of water
Make the trap deeper than that. Allow at least 25 mm more on the outlet drop
check: 500/9.80665 = 51
```

## Finding faults: a sensible order
1. Ask what changed, when it started, and which rooms are affected.
2. Look and listen before touching settings: belts, filters, dampers, water, noise, alarms.
3. Measure at the unit: airflow, air temperatures before and after the coil, water temperatures, pressures, motor current.
4. Compare with the commissioning record.
5. Change one thing at a time and measure again.
6. Write down the cause, the repair and the new readings.

## Fault table
| What you see | Likely causes | Check |
| --- | --- | --- |
| Rooms warm, supply air cold | Airflow too low | Filter, belt, fan direction, closed damper, dirty coil |
| Rooms warm, supply air warm | Not enough cooling | Water flow and temperature, valve, outdoor damper stuck open |
| Rooms cold and damp | Too much airflow for the load, unit too big, coil not cold enough | Coil leaving temperature, water temperature, fan speed |
| Water leaking | Blocked drain, shallow trap, air too fast over the coil | Trap depth, pan slope, coil face speed |
| Noise and vibration | Bearings, belts, balance, loose panels, unstable fan | Vibration reading, duty point |
| High motor current | More airflow than design, wrong voltage, bearing fault | Airflow, voltage, speed |
| Low motor current | Low airflow, slipping belt | Filter, dampers, belt |
| Bad smell | Dirty coil or pan, dry trap, poor intake position | Pan, trap, intake surroundings |
| Doors hard to open | Supply and return out of balance | Outdoor, return and exhaust airflow |

## Two checks worth knowing
**Is outdoor air really coming in?** Compare three temperatures.
= Outdoor air share (%) = (return - mixed) / (return - outdoor) x 100
**How much is the coil doing?** Multiply airflow by the drop in enthalpy across it, using the mixed air and coil calculator.
```example Outdoor air share
Return 25 °C, outdoor 34 °C, mixed 26.8 °C
Share = (25 - 26.8) / (25 - 34) = 20%
check: (25-26.8)/(25-34)*100 = 20
```
This check is poor when outdoor and return temperatures are close. Measure the airflow instead.

## Keeping it healthy
Filters, coils, drains, belts, bearings and dampers cause most faults, and all of them can be found early. Use the air handler checklist in this library, and keep the readings so that you can see a slow change.
!> Lock and tag the power before you open a fan section. A fan can keep turning, or be turned by the wind, after the power is off.
