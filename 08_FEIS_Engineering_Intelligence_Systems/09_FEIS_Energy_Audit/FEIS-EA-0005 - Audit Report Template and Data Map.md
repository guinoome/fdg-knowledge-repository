---
id: FEIS-EA-0005
title: Audit Report Template and Data Map
status: PROPOSED - for founder correction; no app code has been written
owner: FEIS
parent: FEIS-EA-0000
created: 2026-12-28
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
independent_review: "done 2026-12-28, same-provider fresh reviewer; findings fixed"
engineer_review: pending
tags: [feis, energy-audit, report, template]
---

# Audit report template and data map

FDG's own layout, in the usual order of an energy audit, with complete savings and annex parts. The DOE circulars that were read do not prescribe one, so **compare it with the current portal form before the first real report**.

**Source codes:** S set-up, B bills, R accepted readings, E equipment, C calculated, J auditor's judgement.

| Chapter | Contents | Source | Cannot be issued if |
|---|---|---|---|
| Cover and signatures | Building, audit year, level, revision, auditor, validation | S | C13, C20 |
| 1. Summary | Total use, cost, index, three biggest users, five best measures with saving and payback, limits of the audit | C, J | A number differs from its chapter |
| 2. Introduction | Purpose, scope, what was left out | S | |
| 3. Building | Use, year, floors, area by type and where each area came from, hours | S | Gross area missing |
| 4. Method | Steps, dates, people, sample sizes, whether the auditor visited | S, R | |
| 5. Rules and references | The rules used, with date and version | S | An old rule version |
| 6. Instruments | Make, model, serial, accuracy, calibration | R | C4 |
| 7. Building profile | Equipment list, areas, envelope, occupancy | E, R, B | C8, C19 |
| 8. Energy use and cost | 12-month tables and charts for each source, peak, load factor, price, total in kWh-equivalent, conversion factors, generator and solar output | B, C | C7, C8 |
| 9. Where the energy goes | Calculated and measured power side by side, hours and their source, balance against the electricity supply, unexplained part, big energy users | R, C | C6, C10, C11, C12 |
| 10. Performance | EUI, BEI if the terms are known, use by area, lighting density, comfort readings, cooling efficiency | C | C9, C14 |
| 11. Analysis | Links with occupancy or weather, unusual months, what is already done and its proof | C, J | C15 |
| 12. Savings measures | One page each, then a ranked table | C, J | C16, C17 |
| 13. Action plan | No-cost, low-cost and capital; who, when, how savings will be checked | J | |
| Annexes | A readings; B photos; C bills; D calibration; E assumptions; F calculations; G checks and explanations; H certificates | all | C5, C18 |

## One page per savings measure

| Item | Example, made-up data |
|---|---|
| What is happening now | 400 lamps at 32 W with ballast, on 4,380 h a year |
| What to do | Replace with 16 W LED |
| Saving a year | 28,032 kWh, ₱280,320 at ₱10 per kWh |
| Cost | ₱320,000, from a supplier's quotation (attach it) |
| Simple payback | 1.14 years |
| How sure | Hours from interview, so **medium** |
| Risk or side effect | Check light levels after the change |
| How to prove it later | Same lamps, same hours, measured before and after |

## Words

- Sentences are filled from results, for example: "Air conditioning used **640 MWh, 53.3%** of the electricity." The number cannot be typed over.
- The auditor writes the meaning. The app may suggest wording, marked as a suggestion until accepted.
- Every table has its unit, period and source line. Figure and table numbers are made by the app.
- The app does not print "compliant", "approved" or "certified". It prints what was checked and by whom.

## Issue and change

The first issue is Revision 0 with a frozen copy of its data. Any change makes a new revision with a list of what changed. Old revisions stay readable.
