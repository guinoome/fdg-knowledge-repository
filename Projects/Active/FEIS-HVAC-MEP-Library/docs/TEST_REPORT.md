# Test report

**Date:** 2026-12-28 · **Library:** version 1 · **App:** 0.3.0 (build 4) · **Status:** technical pass. No licensed engineer has reviewed the content, and it has not yet run on a physical phone.

> Since 2026-12-28 no current app shows the library. The two app sections below describe versions 0.2.0 and 0.3.0 of the reviewer.

These are the results the runs actually produced. How the app itself was tested, run by run, is in the [reviewer's test report](../../FEIS-Master-Plumber-Reviewer/docs/TEST_REPORT.md).

## The content and the calculations

Run with `python -m unittest discover -s scripts/tests` and `python scripts/build_library.py`, on the owner's PC and in the CI job "HVAC and MEP library".

| Check | Result |
|---|---|
| All 22 titles are present: 11 guides, 7 calculator sets, 4 templates | pass |
| Every calculator against a second calculation, written separately in the test file | pass: 4,132 results across 24 calculators agree within 0.4%, or 0.02 for very small values |
| Air and water properties against published table values | pass: vapour pressure within 0.1%, water density within 0.05%, water viscosity within 2.5% |
| Two results against the worked figures in NISTIR 5132 (door force 133 N, stack effect 16 Pa) | pass |
| Worked examples in the text match what the app calculates | pass: 92 examples |
| Trackers against hand-calculated totals | pass: bill of quantities, VRF schedule, RFIs, price list, jobs, expenses |
| Bad formulas and typical content mistakes are refused | pass |
| The published pack is the same as a fresh build | pass |

The second calculation was written by the same AI assistant. It catches slips in formulas, but **not a wrong choice of method**. That needs an engineer.

## In the app, simulated

| Test class | Tests | What it shows |
|---|---|---|
| `LibraryCalcTest` | 9 | The phone's formulas give the same answers as the builder's. All 72 solved calculator cases are reproduced. Trackers match hand-calculated figures. Wrong numbers are explained and the answer is held back. Spreadsheet files never contain a live formula. |
| `LibraryStorageTest` | 4 | A newer library is downloaded, kept and used offline. A tampered, wrong or too-new one changes nothing. A damaged saved copy falls back to the built-in library. Projects, checklists and typed values survive. |
| `AppFlowTest` | 1 | The real app from the dashboard: a guide, a calculator, an RFI, a checklist, then study and an exam. |

## On emulators

Run 51462892908, on Android 8, 14 and 15. The first row used the signed file that was then published, with the network off. The second used a test build of the same code that looks for content on a throwaway branch.

| Check | Android 8 | Android 14 | Android 15 |
|---|---|---|---|
| Library: a guide shows its sources; a calculator keeps a new value after the app is force-stopped; an RFI and a checklist are kept too | 3 of 3 | 3 of 3 | 3 of 3 |
| Sync: library version 2 and question pack 3 are downloaded over the real network, then opened with the network off | pass | pass | pass |

Run 52148078413 repeated both checks for app 0.3.0 on the same three Android versions, with the same results.

In the calculator check, 1,000 L/s gives a 500 mm round duct at 5.09 m/s, or 650 × 300 mm. Both were also worked out by hand.

## Not covered

- **Review by a licensed engineer.** This is the most important open item.
- **A physical phone.** The library left the app before the owner tried it on one.
- **A sync from `main`.** Phones look for new content on `main`, so it starts working after the merge. The same download was tested from a throwaway branch.
- **Every calculator and tracker by hand on a phone.** The emulators used one calculator, one tracker and one checklist. The rest are covered by the calculations above.
- **Comparison with commercial software** or with a finished project.
