---
id: FEIS-EA-0002
title: Field Data Forms and Equipment Catalogue
status: PROPOSED - for founder correction; no app code has been written
owner: FEIS
parent: FEIS-EA-0000
created: 2026-12-28
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
independent_review: "done 2026-12-28, same-provider fresh reviewer; findings fixed"
engineer_review: pending
tags: [feis, energy-audit, field-forms, equipment]
---

# Field data forms and equipment catalogue

What the technician records. The catalogue lists systems commonly found in hotels and commercial buildings. The form fields are FDG's proposal.

**Mark in the tables:** ● must have, ○ if available.

## 1. Every machine

| Field | | Notes |
|---|---|---|
| Tag, name, type | ● | Scan a tag or create one |
| Building, floor, area | ● | From the area list |
| Panel and breaker | ○ | Needed to avoid counting a load twice |
| Quantity, and how many run together | ● | "3 installed, 2 running, 1 standby" |
| Maker, model, serial, year | ○ | Nameplate photo is ● |
| Rated kW, volts, amps, phase, Hz, rpm, efficiency, power factor | ● where shown | "Not readable" is allowed |
| Speed control | ● | Fixed, star-delta, variable speed, other |
| Condition and remarks | ● | Good, worn, faulty, not running |
| Running hours a day, days a week, months a year | ● | With how it is known: hour meter, building system, logbook, interview, assumption |

## 2. Every power reading

| Field | | Notes |
|---|---|---|
| Machine state | ● | Running steady, cycling, standby, off |
| Volts: L1-L2, L2-L3, L3-L1 | ● three-phase | Single-phase: one value |
| Amps: L1, L2, L3 | ● three-phase | Single-phase: one value |
| Power factor | ● | **Measured** or **estimated**. Never left silent |
| True kW from the meter | ○ | If the instrument shows it, it beats the worked-out value |
| Hz, load % or speed on the drive | ○ | For variable-speed equipment |
| How long it was logged | ○ | Spot, minutes, hours or days |
| Instrument | ● | From the instrument list |
| Photo of the display | ● | |
| Time, person | auto | |

A spot reading on a machine that cycles or changes speed does not give its average power. The app asks for a longer log or marks the result low-confidence.

## 3. Extra fields by type

| System | Types in the catalogue | Extra fields |
|---|---|---|
| Cooling plant | Chiller, cooling tower, primary, secondary and condenser pumps | Chilled and condenser water in and out temperature ●, water flow ○, compressor load % ○, suction and discharge pressure ○, setpoint ● |
| Air side | Air handling unit, make-up air unit, fan-coil, split, window unit | Supply and return temperature and humidity ●, airflow or face speed ○, filter condition ●, valve and control type ○ |
| Ventilation | Supply, exhaust, toilet, kitchen, induction, pressurisation and smoke fans | Airflow ○, controlled by ●, emergency-only? ● |
| Hot water | Heat pump, circulation pumps by zone, storage tank, boiler | In and out temperature ●, setpoint ●, fuel and burner rating ●, insulation ●, stack temperature ○ |
| Water and wastewater | Transfer, booster, sump, sewage and lift-pit pumps, pressure tank | Flow and pressure ○, start and stop control ●, starts per hour ○ |
| Lifts | Passenger, service, escalator | Load, speed, stops ●, regenerative? ○, trips or running hours ● |
| Fire protection | Fire pump, jockey pump | Test run hours only ● |
| Laundry and kitchen | Washer, dryer, ironer, oven, refrigeration, dishwasher, hood | Energy source: electric, gas, steam ●, cycles a day ○ |
| Lighting | By area and lamp type | Lamp watts **including ballast or driver** ●, quantity ●, control ●, light level at the work plane ● |
| Power and small loads | Panels, office and guest equipment, fire alarm, cameras, sound | Panel reading ● for groups |
| Standby power | Generator | Rating ●, hours ●, fuel used ●, kWh made ● (from its meter; if it has none, say "estimated" and how) |
| Solar | Rooftop panels and inverters | Rating ●, kWh made each month ●, kWh sent back to the grid ● |
| Fuel users | Gas ranges, boilers, dryers | Meter or tank readings at start and end ○ |

## 4. Areas

Lobby, dining, commercial spaces, guest rooms, corridors, function rooms, offices, kitchen, laundry, gym and spa, pool, staff areas, stores, electrical and mechanical rooms, chiller area, pump room, lift lobbies, car park, roof.

For each: floor area and **where the area came from** ●, air-conditioned or not ●, hours used ●, temperature, humidity and light readings ●, lighting list ●.

## 5. Building envelope

| Part | Record |
|---|---|
| Walls, roof | Build-up, colour, insulation, visible damage, photo |
| Windows, glass walls, skylight | Glass type, frame, area by direction, shading, film, gaps |
| Doors and openings | Air curtain, closer, leaks, how long open |
| Heat-loss number (U-value) | From a drawing, a product sheet or a standard table. The source is required |

One material must be described once. Two descriptions of the same glass are a failed check.

## 6. Bills and operations

- **Electricity:** 12 to 36 months, always including the complete previous calendar year. A bill that crosses the year-end is split by days and marked estimated. Record dates, kWh, peak kW, reactive energy or power factor, total cost, meter multiplier, bill scan.
- **Diesel, gas and other fuel:** *used*, not only bought; opening and closing stock; which machine used it.
- **Occupancy or output:** rooms sold, guests, covers or hours open, by month.
- **Weather:** average temperature or cooling degree days for each month, with the weather station and source.
- **Schedules:** operating hours for each main area and system.
- **What was already done:** date, what changed, saving claimed, proof.

A fuel bought in one month and burned in the next will look like a spike followed by zero. The app asks for the stock readings when it sees that pattern.

## 7. Instruments

| Instrument | Used for |
|---|---|
| Three-phase power meter or logger with power factor | Real kW and load profile |
| Clamp meter and multimeter | Amps and volts |
| Temperature and humidity meter | Comfort, cooling |
| Anemometer | Airflow |
| Light meter | Light levels |
| Infrared thermometer or thermal camera | Hot spots, insulation |
| Ultrasonic flow meter | Chilled water flow, hired when needed |

Each needs maker, model, serial, **last calibration, next due** and a certificate file. A firm that applies to the DOE for energy-audit certification must also submit its instrument list. That form asks for year purchased, quantity and year of last calibration ("NA" or "NC" where there is none), so the app records these and can print the list.

**Safety:** only a qualified person takes live electrical readings, under the site's own permit and protective equipment. The app asks who that person is. It gives no instruction to open a live panel.

## 8. Counting repeated items

Large buildings repeat the same item many times. The auditor sets a sample: how many to measure, from which floors, and why. The app shows "8 of 120 measured" wherever the result is used. A sample is never shown as if every item had been measured.
