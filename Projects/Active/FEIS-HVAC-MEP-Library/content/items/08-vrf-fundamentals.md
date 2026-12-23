---
id: vrf-fundamentals
number: 8
kind: guide
version: 1
title: VRF System Fundamentals
summary: What VRF is, what each part does, and how it differs from ordinary split units.
source: SRC-FDG-METHOD | General engineering explanation; the numbers in the example are recalculated by the builder
source: SRC-UFC-341001 | 2-13.2 to 2-13.5, VRF requirements
related: vrf-engineering vrf-workbook beginners-guide
---
## The idea
VRF means variable refrigerant flow. One outdoor unit, or a group of them, serves many indoor units through a shared pair of copper pipes. The system changes the amount of refrigerant to match what each room needs at that moment.
Some makers use other trade names for the same idea.

## How it differs from split units
| | Split units | VRF |
| --- | --- | --- |
| Outdoor units | One for each room | One group for many rooms |
| Pipes | A pair for each room | Shared, with branches |
| Part-load control | On its own | Whole system balances itself |
| If the outdoor unit fails | One room is affected | Many rooms can be affected |
| Refrigerant in one circuit | Small | Large, so leak safety matters more |
| Design | Simple | Needs careful pipe and capacity checks |

## The main parts
- **Outdoor unit:** holds the compressors, heat exchanger, fan and main controls.
- **Inverter compressor:** changes speed, so it can run gently for hours instead of starting and stopping.
- **Branch joints and headers:** split the refrigerant between indoor units in the right proportion.
- **Indoor units:** wall, cassette, ducted, floor or ceiling types, each with a fan, coil and filter.
- **Electronic expansion valve:** in each indoor unit, opens in small steps to feed the right amount of refrigerant.
- **Controllers:** room thermostats, plus a central controller for schedules and limits.

## What happens when one room gets warm
1. The room sensor reads above the set temperature.
2. The indoor unit opens its expansion valve, and more refrigerant flows through the coil.
3. The outdoor unit sees the suction pressure rise.
4. The compressor speeds up until the pressure returns to its target.
5. As the room cools, the valve closes a little and the compressor slows down.
No signal needs to say "start" or "stop". The pressure itself carries the message.

## Two types
- **Heat pump, two pipes:** all rooms cool, or all rooms heat, at one time. The usual choice in a hot climate.
- **Heat recovery, two or three pipes:** some rooms cool while others heat, moving heat between them. Useful in cool climates, or where hot water is needed all year.

## Why it saves energy
A compressor at part speed, with its full-size heat exchangers, works against a smaller temperature gap. The fan and compressor both use less power. The saving depends on many hours at part load. If all rooms run at full load all day, the advantage over good split units is small.
```example What part load does to a bill
A system needs 20 kW of cooling. At full load its COP is 3.2, so it draws 6.25 kW
At half load its COP is 4.5, so 10 kW of cooling draws 2.22 kW
Half the cooling takes only 36% of the power
check: 20/3.2 = 6.25
check: 10/4.5 = 2.22
check: 2.22/6.25*100 = 36
```
> The COP values are an illustration. Use the part-load table of the model you are considering.

## Strong points and limits
**Strong points:** separate control for each room, small pipes, quiet indoor units, good part-load efficiency, and installation in stages.
**Limits:** higher first cost, a large refrigerant charge, little outdoor air on its own, special tools and training, and parts from one maker only.

## Terms you will hear
| Term | Meaning |
| --- | --- |
| Connection ratio | Indoor capacity divided by outdoor capacity |
| Diversity | Rooms do not all need full cooling at the same time |
| Equivalent length | Real pipe length plus an allowance for bends and joints |
| Superheat | How far the gas is above its boiling temperature |
| Subcooling | How far the liquid is below its condensing temperature |
| Oil return | A cycle that brings oil back to the compressor |
| Defrost | A cycle that melts ice from the outdoor coil when heating |

## Care for the owner
- Clean the indoor filters every month, or more often where it is dusty.
- Keep plants, walls and laundry away from the outdoor unit, so that air can move.
- Do not switch off the breaker every night. The compressor oil needs its heater.
- Write down any error code before resetting it.
- Call a trained technician for anything that opens the refrigerant circuit.
