---
id: FEIS-EA-0003
title: Calculation Rules, Checks and Test Answers
status: PROPOSED - for founder correction; no app code has been written
owner: FEIS
parent: FEIS-EA-0000
created: 2026-12-28
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
independent_review: "done 2026-12-28, same-provider fresh reviewer; findings fixed"
engineer_review: pending
tags: [feis, energy-audit, calculation, checks, tests]
---

# Calculation rules, checks and test answers

Every number here is made up for testing. The answers were worked out with a separate script, not by hand. A qualified engineer must still check the method before use.

## 1. Rules for all calculations

1. One formula library serves the phone, the office and the report.
2. Work with full precision; round only when showing.
3. Every result keeps its formula version and its inputs.
4. A missing input gives "cannot calculate" and says what is missing. It never becomes zero.
5. Each result carries the weakest quality of its inputs, from best to worst: **M** measured, **B** bill, **N** nameplate, **A** assumed or estimated. A reading with an estimated power factor is A.
6. The yearly energy total is rounded to a whole kWh before the DOE type is chosen.

## 2. Formulas

| # | Result | Formula |
|---|---|---|
| F1 | Three-phase power, kW | √3 × average line volts × average amps × power factor ÷ 1000 |
| F2 | Single-phase power, kW | volts × amps × power factor ÷ 1000 |
| F3 | Volts or amps unbalance, % | largest difference from the average ÷ average × 100 |
| F4 | Motor load, % | input kW × motor efficiency ÷ rated output kW × 100 |
| F5 | Cooling made, kW | water flow (L/s) × 4.19 × temperature difference (°C) |
| | Tons of refrigeration (TR) | cooling kW ÷ 3.517 |
| | Efficiency (COP) and kW per TR | cooling kW ÷ input kW; input kW ÷ TR |
| F6 | Airflow, L/s | average speed (m/s) × area (m²) × 1000 |
| F7 | Energy, kWh | average kW of one unit × units running × running hours. With a log, use the logged kWh. For a sample, scale to the full number and label it "from a sample" |
| F8 | Site total, kWh-equivalent | electricity + each fuel × its DOE conversion factor |
| | DOE type | from F8, using the dated limits in FEIS-EA-0004 |
| F9 | Energy use intensity (EUI) | F8 ÷ gross floor area |
| | DOE building energy index (BEI) | (TBEC − NAC − DCEC) ÷ [(GFA − CPA − DCA) − (GLA × FVR)] × AWH ÷ WOH |
| F10 | Load factor | kWh ÷ (peak kW × hours in the period) |
| F11 | Electricity supply, kWh | grid bill + generator output + solar used on site |
| | Unexplained part, % | (supply − sum of systems) ÷ supply × 100. Electricity only; each fuel is balanced on its own |
| F12 | Lighting power density (LPD), W/m² | installed lamp watts including ballast or driver ÷ floor area |
| F13 | Link with occupancy or weather | straight-line fit: slope, base load, R² and number of points |
| F14 | Yearly saving, cost and simple payback | (before kWh − after kWh); saving × price; project cost ÷ yearly peso saving |
| F15 | Calculated power of a system, kW | motors: rated output ÷ efficiency × expected load × units running; other equipment: rated input × units running × use factor. The expected load and use factor are assumptions and need a source |
| | Difference, % | (measured − calculated) ÷ calculated × 100 |

**Notes**

- F1 uses average amps, so it is only fair when the phases are close. When amps differ by more than 10%, use a meter that reads true power.
- BEI terms are listed in FEIS-EA-0004. AWH and WOH need the DOE's own explanation before use; the circular gives only short definitions.
- F12 needs installed watts. A light-meter reading divided by an assumed lamp efficiency is **not** LPD and must not be compared with an LPD limit.
- F13: fewer than 12 points is shown as "too few points". R² below 0.50 is shown as "no clear link". The words "strong" or "correlated" need the number beside them.
- F14: when two measures act on the same system, work out the second from what is left after the first.
- Generator electricity: count its **fuel** in F8 (the DOE total) and its **kWh made** in F11 (the balance). Never both in the same sum.
- The circular does not say how on-site solar counts in F8. Ask the DOE; until then show the total with and without it.

## 3. Test answers

| Test | Input | Answer |
|---|---|---|
| T1 | 400 V, 52 A, PF 0.86, three-phase | 30.98 kW |
| T2 | 230 V, 8.4 A, PF 0.92, single-phase | 1.777 kW |
| T3 | 398, 402, 391 V | average 397.0 V, unbalance 1.51% |
| T4 | T1 result, efficiency 92%, rated 37 kW | 77.0% load |
| T5 | 18 L/s, 5.0 °C difference, 72 kW input | 377.1 kW, 107.2 TR, COP 5.24, 0.672 kW/TR |
| T6 | 3.2 m/s through 0.6 × 0.4 m | 768 L/s |
| T7 | 400 lamps, 16 W saved each, 4,380 h | 28,032 kWh |
| T8 | 1,200,000 kWh; 20,000 L diesel at 10.7; 3,000 kg LPG at 13.6 | 1,454,800 kWh-equivalent, commercial Type 2 |
| T9a | T8 total, 6,000 m² gross | EUI 242.47 kWh/m² a year |
| T9b | TBEC 1,454,800 (the T8 total); NAC 120,000; DCEC 30,000; GFA 6,000; CPA 800; DCA 50; GLA 4,000; FVR 5% (entered as 0.05); AWH 60; WOH 72 | BEI 219.66 |
| T10 | 100,000 kWh, 230 kW peak, 30 days | load factor 0.604 |
| T11a | Systems 640, 260, 90, 70, 45 and 65 MWh; bill 1,200 MWh | 1,170 MWh explained, 30 MWh (2.5%) unexplained |
| T11b | Bill 1,200, generator 20, solar used 30, systems 1,220 MWh | supply 1,250 MWh, 30 MWh (2.4%) unexplained |
| T12 | 400 lamps at 32 W including ballast, 1,600 m² | 8.0 W/m² |
| T13 | x = 10, 20, 30, 40; y = 110, 125, 150, 165 | slope 1.9, base 90.0, R² 0.989; also shown as "too few points" |
| T14 | T7 saving, ₱10 per kWh, ₱320,000 cost | ₱280,320 a year, payback 1.14 years |
| T15 | Commercial totals 50,000 / 50,001 / 500,000 / 500,001 / 4,000,000 / 4,000,001 | Other / Type 1 / 1 / 2 / 2 / 3 |
| T16 | Two of three pumps run, 30.98 kW each, 5,000 h | 309,800 kWh |
| T17 | Type 1; Type 2 that filed only a Level 1 before; the same building one audit later; Type 2 with a Level 2 before; Type 2 with no audit before | Level 1; Level 1; Level 2; Level 2; Level 2 |
| T18 | Two pumps, 37 kW output, 92% efficient, 75% expected load; measured 72.0 kW | calculated 60.33 kW, difference +19.4% |

The factors 10.7 kWh per litre and 13.6 kWh per kilogram are **test inputs only**. The DOE says to use its latest published values; those have not been confirmed.

## 4. Automatic checks

**Ask** = question to the technician at the machine. **Look** = shown to the auditor. **Stop** = the report cannot be issued.

| # | Check | Level |
|---|---|---|
| C1 | A value outside the range table below; watts typed as kW | Ask |
| C2 | Motor load (F4) above 110%; other equipment above 110% of rated **input**. A motor normally draws more than its rated output, so input is never compared with output | Ask |
| C3 | Volts unbalance above 2%, amps unbalance above 10% | Ask, Look |
| C4 | Instrument has no calibration date, or it is overdue | Look; Stop unless explained |
| C5 | An **accepted** reading without its photo or machine state. An item marked "not measured" needs its reason instead | Stop |
| C6 | Running hours longer than the period, or round-the-clock hours for something that starts and stops, such as a lift or a booster pump | Look; Stop unless there is a source |
| C7 | The previous calendar year not complete; a month of bills missing, overlapping or duplicated; a month with zero fuel beside a spike | Look; Stop if missing |
| C8 | Any table whose rows do not add up to its total | Stop |
| C9 | The same quantity shown with two values in two tables | Stop. The template reads one record, so this also catches typed-over text |
| C10 | Calculated and measured power (F15) differ by more than 20% **for any one system**, even if the totals agree | Look; Stop unless explained |
| C11 | Unexplained part of the supply above 10%, or below zero | Look; Stop unless explained |
| C12 | "Other loads" used as a balancing figure | Stop. It must be labelled "unexplained" |
| C13 | DOE type or audit level typed by hand, or based on an old rule version | Stop |
| C14 | A comparison with a limit that uses a different basis (light level against W/m², listed area against gross area) | Stop |
| C15 | "Strong link", "good agreement" or "efficient" without a number beside it | Stop |
| C16 | A savings measure without saving, cost, payback, basis and priority | Stop |
| C17 | Savings on one system add up to more than that system uses | Stop |
| C18 | A figure, table, year or annex mentioned but missing, repeated or wrong | Stop |
| C19 | One item described in two ways | Look |
| C20 | Name, certificate number or validity of the auditor missing or expired; an in-house Type 2 or 3 audit without its validation certificate; a cross-audited or validated report without its certification or project agreement | Stop |

**Ranges for C1**

| Value | Ask if outside |
|---|---|
| Volts | ±10% of the system voltage chosen for the panel |
| Power factor | 0.30 to 1.00 |
| Supply frequency | 57 to 63 Hz (a speed drive's output is separate) |
| Chilled water; condenser water | 3 to 20 °C; 20 to 45 °C |
| Room air; humidity | 10 to 45 °C; 20 to 100% |
| Running hours | 0 to 24 a day |

"Unless explained" means the auditor writes the reason, and the reason is printed in the report. The percentages are FDG starting values to be tuned with a certified auditor. They are not DOE or ASHRAE limits.
