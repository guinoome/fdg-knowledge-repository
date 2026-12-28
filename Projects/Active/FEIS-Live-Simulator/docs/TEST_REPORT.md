---
title: FEIS Live Simulator, test report
status: DRAFTED
owner: FEIS
created: 2026-12-28
project: FEIS-SIM-001
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
---

# Test report: water screen 0.1.0

"Passed" means that the test ran and passed. It does not mean that an engineer or the founder has accepted the app.

## On the builder's computer, screens build 5

| Test | Result |
|---|---|
| Numbers, checks, words, chart, drawing, saved work, project record | 83 of 83 passed |
| The page in a real browser: 12 screen sizes, large text, keyboard, contrast, 3D, report, saved work | 41 of 41 passed |
| Second opinion: another program in another language, 900 random systems (seeds 20261228, 1 and 2) | None different. Largest gap 0.0136% |
| 23 lines broken on purpose, one at a time (build 4) | A test noticed all 23 |

## On Android, GitHub run 52203770847, commit `e5bf085a`, screens build 4

| Part of `android/emulator_test.py` | Android 11 | Android 15 |
|---|---|---|
| `first_use_without_network` | Passed, flat drawing (web engine 83) | Passed, 3D building (web engine 124) |
| `report_print_and_share` | Passed | Passed |
| `large_text_and_sideways` | Passed | Passed |
| `the_phone_stops_the_drawing` | Passed | Passed |
| `updates` | Failed at the last step | Failed at the last step |
| `live_source` | Passed | Passed |

Android 9: `old_phone` passed. Its web engine is from 2018 and cannot run the page, so the app says what to update.

In `updates` the tampered and the broken update were handled as they should be. The good update could not be confirmed: the test looked for words at the bottom of the page, below the screen. The test now looks at the top. Until a run passes, the project record says FAILED.

## Code review

The builder's own review of the whole branch on 2026-12-28 found seven faults that matter. Each was first shown by a failing test and then repaired: unreadable saved work was overwritten without a word; the project record called tests passed before they had run; the report could call a sample the user's own number; saving under a used name and opening saved work threw work away without a word; Auto said that a size fits while the suction was over its limit; damage in a system that was not on screen went unsaid. No second AI provider and no engineer has reviewed the code.

## Not tested

- On a real phone. The founder's phone comes first.
- By a licensed engineer or master plumber: formulas, limits and words.
- With a screen reader used by a person. The emulator test reads the names of the parts, no more.
- By a second AI provider: the `codex` command is not installed on the builder's computer.

## Known limits

- On a phone lower than about 690 px, a warning under the building needs a short scroll.
- A web engine older than about 2020 cannot run the page. It gets a message. The 3D building needs an engine from late 2021; older ones get the flat drawing.
- Pump efficiency follows an assumed hill through the best point. The app says so.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[Projects/Projects_Master_Index|Projects Master Index]] → [[Projects/Active/FEIS-Live-Simulator/README|FEIS Live Simulator]] → this report
