---
id: beginners-guide
number: 6
kind: guide
version: 1
title: HVAC Beginner's Guide
summary: The basics of cooling, airflow and equipment in plain words, with the units and terms you will meet.
source: SRC-FDG-METHOD | Definitions and unit conversions; the numbers are recalculated by the builder
source: SRC-NIST-SP811 | Conversion factors
source: SRC-FEMP-OM3 | 9.1.1, lockout and tagout
related: cooling-load vrf-fundamentals ac-energy maintenance-checklists
---
## What HVAC means
HVAC stands for heating, ventilating and air conditioning. In a tropical country the work is mostly cooling, drying and moving air. A good system gives four things: a comfortable temperature, reasonable humidity, clean fresh air, and little noise.

## Air conditioners move heat
An air conditioner does not make cold. It picks up heat indoors and lets it go outdoors. A liquid called refrigerant carries the heat, by boiling where we want cold and turning back to liquid where we want to lose heat.
1. **Evaporator, indoors:** cold liquid refrigerant boils and takes heat from the room air. Water from the air also collects here and drains away.
2. **Compressor:** squeezes the refrigerant gas, so that it becomes hot and high in pressure. This part uses most of the electricity.
3. **Condenser, outdoors:** the hot gas gives its heat to outdoor air and turns back to liquid.
4. **Expansion valve:** drops the pressure, so the liquid becomes very cold, and the cycle starts again.

## The units you need
| Quantity | Units | Good to know |
| --- | --- | --- |
| Cooling | kW, Btu/h, ton (TR) | 1 ton = 3.517 kW = 12,000 Btu/h |
| Airflow | L/s, m³/h, CFM | 1 L/s = 3.6 m³/h = 2.119 CFM |
| Pressure, air | Pa, in. w.g. | 1 in. w.g. = 249 Pa |
| Pressure, water | kPa, m of water, psi | 1 m of water = 9.81 kPa |
| Efficiency | COP, EER | EER in Btu/h per W = 3.412 x COP |
```example Reading a nameplate
Cooling 12,000 Btu/h is 3.52 kW
Power input 1,000 W, so COP = 3.52 and EER = 12.0
check: 12000/3412.142 = 3.52
check: 12000/3412.142/1 = 3.52
check: 12000/1000 = 12.0
```
> The "HP" on a small air conditioner is a trade name for its size, not its electric power. A "1 HP" unit gives roughly 9,000 Btu/h and draws well under a kilowatt.

## Temperature and humidity
- **Dry bulb:** what an ordinary thermometer shows.
- **Wet bulb:** what a thermometer with a wet cloth shows. The drier the air, the lower it reads.
- **Relative humidity:** how full of water vapour the air is, compared with the most it can hold at that temperature.
- **Dew point:** the temperature at which water starts to form. A pipe colder than the dew point will sweat.
```example Why pipes sweat
Room air at 28 °C and 75% humidity has a dew point of 23.2 °C
A chilled water pipe at 7 °C is far below that, so it needs sealed insulation
check: solve(x,1,40,psat(x)-0.75*psat(28)) = 23.2
```

## Kinds of systems
| System | Where you see it |
| --- | --- |
| Window or portable unit | One small room |
| Split type | Homes, small offices and shops |
| Multi-split and VRF | Several rooms on one outdoor unit |
| Packaged or ducted unit | Restaurants, halls, retail |
| Chilled water | Malls, hospitals, towers, factories |

## The main parts of an air system
Air is pulled from the room through the **return**, mixed with some **outdoor air**, cleaned by a **filter**, cooled by a **coil**, moved by a **fan**, and sent back through **supply ducts** and **diffusers**. Water taken from the air leaves through the **condensate drain**. A blocked drain is one of the most common service calls.

## Choosing a room unit
Size depends on the sun, the roof, the people and the equipment as well as the floor area. Use the room cooling load calculator and compare the answer with the unit's rated cooling.
- Too small: it runs all day and never reaches the set temperature.
- Too big: it stops too soon, leaves the room damp and wears out sooner.

## Working safely
!> Electricity, pressure, height and refrigerant can each kill. If you are not trained and authorised for a task, do not do it.
- Switch off, lock and tag the power, then test that it is dead. Capacitors can still hold a charge.
- Wear eye protection and gloves when handling refrigerant. Liquid refrigerant freezes skin.
- Never heat a pipe or cylinder that is under pressure.
- Ventilate the space. Leaked refrigerant pushes out the air you breathe.
- Some newer refrigerants, such as R-32, can burn. They need the right tools and training.
- Recover refrigerant with proper equipment. Do not release it into the air.
- Tie off when working at height, including at outdoor units on ledges.

## First tools to learn
- Digital clamp meter, to read current and voltage.
- Thermometer with two probes, to compare air entering and leaving.
- Manifold gauges or digital probes for refrigerant pressures.
- Vacuum pump and vacuum gauge.
- Anemometer, for air speed.

## Where to go next
1. Learn the parts on a real split unit, with the power off.
2. Read the cooling load guide and work out the load for one room at home.
3. Learn basic electrical troubleshooting.
4. Take a recognised training course and the certification your work requires.
