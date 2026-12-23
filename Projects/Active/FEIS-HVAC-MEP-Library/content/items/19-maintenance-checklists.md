---
id: maintenance-checklists
number: 19
kind: template
version: 1
title: Maintenance Checklists
summary: Tap-through checklists for eight kinds of equipment. Each visit is saved, with notes for anything that needs work.
source: SRC-FEMP-OM3 | Checklists for chillers (9.4.10), towers (9.5.9), air handlers (9.7.6), fans (9.8.11), pumps (9.9.11) and motors (9.10.10), restated in our own words
source: SRC-FDG-METHOD | Split unit and VRF lists: general practice
related: ahu-selection chilled-water ac-energy
---
## How to use them
Start a new check for each piece of equipment and give it a name, such as "AHU-3, 5th floor". Mark each line OK, needs work or not applicable, and add a note where you find a problem. You can share the result as text.
The times shown are common starting points. The maker's manual, the warranty and the law come first.
!> Lock and tag the power before you open equipment. Opening a refrigerant circuit is work for a trained and certified technician.

```checklist split-ac
title: Split-type air conditioner
intro: For wall, cassette and ducted split units.
# Every month
- Clean or replace the air filters | More often near roads or kitchens
- Check that the drain runs freely | Pour in a cup of water
- Listen for new noise or vibration
- Keep the outdoor unit clear on all sides
# Every 3 to 6 months
- Clean the indoor coil, fan wheel and drain pan
- Wash the outdoor coil | Low pressure, in the opposite direction to the airflow
- Check pipe insulation for gaps and sweating
- Tighten electrical terminals | Power off and locked
- Measure air entering and leaving the indoor unit | Write both temperatures in the note
- Measure running current and compare with the nameplate
# Every year
- Check brackets, bolts and anchors for rust
- Check for oil stains at pipe joints | Oil often marks a leak
- Test the breaker, earthing and controls
- Compare this year's readings with last year's
```

```checklist ahu
title: Air handling unit
# Every week
- Look and listen: vibration, noise, water and loose panels
- Check that dampers move and rest in the right position
- Read the pressure across the filters
# Every month
- Replace or clean the filters if the pressure is over the limit
- Check belt tension, wear and pulley alignment
- Check that the drain pan is clean and the trap is full of water
- Check the control valve for leaks and full movement
# Every 6 months
- Grease the bearings with the right type and amount
- Inspect the coil for dirt and bent fins
- Check flexible connections and door seals for air leaks
# Every year
- Clean the coils and drain pan
- Clean the fan wheel and check its balance
- Tighten electrical connections and test the safety switches | Power off and locked
- Check sensors against a trusted instrument
- Measure airflow, motor current and pressures | Compare with the commissioning record
```

```checklist chiller
title: Chiller
# Every day
- Record water temperatures and pressures, in and out
- Record refrigerant pressures or temperatures and motor current
- Check oil level, oil pressure and oil temperature
- Look for leaks, and listen for unusual sound
# Every month
- Check the refrigerant charge and moisture indicator
- Check the flow switches and safety set points
- Check the water treatment results
# Every 6 months
- Test for refrigerant leaks around the whole machine
- Clean the strainers
- Test all safety cut-outs
# Every year
- Send an oil sample for testing, and change the oil and filter if needed
- Inspect and clean the condenser tubes
- Check starter or drive connections with the power locked off
- Test motor insulation
- Compare the efficiency with the first record
# Every few years
- Inspect the evaporator tubes, and test the tubes for thinning | Follow the maker's interval
```

```checklist cooling-tower
title: Cooling tower
intro: Wear a suitable respirator when cleaning. Tower spray can carry Legionella bacteria.
# Every day or week
- Look at the water level, spray pattern and fan
- Check the treatment dosing and blowdown
- Check for overflow and leaks
- Listen for fan, gearbox or belt noise
# Every month
- Clean the basin strainer
- Test water quality | Record the conductivity, and any bacteria test your programme needs
- Check belts, gearbox oil and the fan safety guard
- Check the float valve
# Every 6 months
- Drain, clean and disinfect the basin
- Inspect the fill and drift eliminators for scale, slime and damage
- Check nozzles for blockage
# Every year
- Inspect the structure, ladder and fixings for rust
- Check fan blades, balance and vibration switch
- Check motor bearings, alignment and insulation
```

```checklist pump
title: Pump
# Every day or week
- Look for leaks at the seal or packing | Packing should drip slightly, a mechanical seal should not
- Record suction and discharge pressure
- Listen for a gravel sound, which means cavitation
- Feel or measure bearing temperature
# Every 3 to 6 months
- Grease or change the oil in the bearings
- Check the coupling and its guard
- Check the base bolts
- Clean the suction strainer
# Every year
- Check the alignment of pump and motor
- Measure vibration
- Measure flow, pressure and current | Compare with the pump curve
- Test the standby pump and automatic changeover
```

```checklist fan
title: Fan
# Every week
- Look and listen for vibration and noise
- Check that the airflow and direction are right
# Every month
- Check belt tension, wear and alignment
- Check bearing temperature
# Every 6 months
- Grease the bearings
- Clean the blades and housing
- Check flexible connections, guards and mounts
# Every year
- Check the blades for cracks, rust and loose fixings
- Measure vibration, speed, current and pressure
- Test the interlock with fire alarm or other equipment
```

```checklist motor
title: Electric motor
# Every week
- Look and listen for noise, smell and heat
- Check that air openings are clean and clear
# Every 3 to 6 months
- Grease the bearings if they are the greasable type | Too much grease is as bad as too little
- Check mounting bolts and coupling or belt
- Measure current on each phase | Large differences point to a supply or winding fault
# Every year
- Test the winding insulation | Power off, and drive disconnected
- Tighten the terminals and check the overload setting
- Measure vibration and bearing temperature
- Check the earthing connection
```

```checklist vrf
title: VRF system
# Every month
- Clean the indoor filters
- Check the central controller for alarms | Note the code before resetting
- Check for water leaks at indoor units
# Every 6 months
- Clean the outdoor coils and clear the space around them
- Clean the indoor coils and drain pans
- Test the drain pumps
- Check pipe insulation and supports
# Every year
- Test for refrigerant leaks at joints and units
- Test leak detectors and related fans, where fitted
- Save the operating data with the maker's service tool
- Check power terminals and communication cable | Power off and locked
- Compare total capacity and current with the commissioning data
```
