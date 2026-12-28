# FEIS HVAC & MEP Library

22 original reference titles for heating, ventilating, air conditioning and piping work: 11 guides, 7 calculator sets, and 4 templates and checklists.

> **No app shows this library at the moment.** It was part of the [Master Plumber Reviewer](../FEIS-Master-Plumber-Reviewer/README.md) in versions 0.2.0 and 0.3.0 and left it on 2026-12-28, because that app is only for the exam. The content, calculators and checks stay here, complete. The app code that shows them is in the tag `mpr-v0.3.0`. A separate app is an idea, not a decision.

> **Status: preview, AI-checked.** Written and checked by an AI assistant from the public sources listed in [`content/sources.json`](content/sources.json). **No licensed engineer has reviewed it.** Use it to learn and for first estimates, not to approve a design.

## What is in it

| | Titles |
|---|---|
| **Guides** | 1 Cooling Load Design · 2 Chilled Water System Design · 3 Duct Design and Sizing · 4 Ventilation and Exhaust Design · 5 MEP Pipe Design and Sizing · 6 HVAC Beginner's Guide · 7 VRF Engineering · 8 VRF System Fundamentals · 9 AHU Selection and Fault Diagnosis · 10 MEP Estimators Handbook · 11 AC Energy and Money Saving |
| **Calculators and workbooks** | 12 Duct Pressure Loss and Sizing · 13 Pump Head and Pipe Sizing · 14 Indoor Pool Dehumidification · 15 Stairwell Pressurization · 16 Cooling Load and Air Properties · 17 Estimate, BOQ and Job Costing · 18 VRF Selection Workbook |
| **Templates and checklists** | 19 Maintenance Checklists · 20 RFI Register and Forms · 21 Flat-Rate Price Book · 22 Business and Job Cost Tracker |

Inside those titles are 24 calculators, 6 trackers (projects with entries and totals that can be saved as a spreadsheet file) and 8 maintenance checklists.

The list of topics came from an advertisement for a paid bundle. Nothing was copied from that bundle, and it was not bought or opened. [ADR-001](decisions/ADR-001-original-library-in-the-same-app.md) explains the choice.

## How it reaches the phone

1. The titles are plain text files in `content/items/`.
2. `scripts/build_library.py --write` checks them and builds one versioned file, `content/dist/library-v<n>.json`, plus `manifest.json` with its size and SHA-256.
3. A phone that still has version 0.3.0 of the reviewer checks once a day, when online: it reads `manifest.json` from this repository's `main` branch. If the version is newer it downloads the file, checks the checksum, checks every link and formula, and reworks 72 solved calculator cases on the phone. Only then does it switch to the new version. Anything wrong leaves the old version in use.

A person's own projects, checklists and typed values are kept apart from the library, so an update never touches them. **Syncing works only for content that is on `main`.**

## Changing or adding a title

```bash
python scripts/build_library.py            # check only
python -m unittest discover -s scripts/tests   # recalculate everything a second way
python scripts/build_library.py --write    # write content/dist
```

1. Edit or add a file in `content/items/`. The [format guide](content/README.md) shows every form.
2. Raise `pack_version` and the date in `content/library.json`, and the title's own `version`.
3. If you add or change a calculator, write its answer a second way in `scripts/tests/test_library.py`. The tests fail for a calculator that has no second calculation.
4. Run the three commands, commit, and bring the change to `main`.

A new title, calculator, tracker or checklist needs no new app version. A new *kind* of block does.

## Layout

```
content/items/        The 22 titles, one text file each
content/functions.json  Shared formulas: air and water properties, friction
content/sources.json  Every source, with its edition and what it was used for
content/library.json  Pack version, notice and disclaimer
content/dist/         The published pack (generated; do not edit)
scripts/              Reader, checker and builder, plus the formula language
decisions/  docs/     Why it is built this way, and what was tested
```

## Limits

- The Philippine Mechanical Code, the National Building Code's ventilation rules, and the ASHRAE, SMACNA and NFPA standards were **not** read for this library, so it quotes no values from them. Where a code decides the number, the text sends the reader to the code in force.
- Refrigerant limits come from a manufacturer's page and must be confirmed in the current safety standard.
- Prices and percentages are starting values only.

See the [test report](docs/TEST_REPORT.md) and the [changelog](CHANGELOG.md).
