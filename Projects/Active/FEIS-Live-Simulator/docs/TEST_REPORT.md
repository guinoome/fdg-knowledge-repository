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

## In short

- Every automatic test passes: the numbers, the page, and the app on Android 9, 11 and 15.
- Two checks are open, and only people can do them: using the app on a real phone, and a licensed engineer or master plumber who checks the formulas, limits and words.
- Until both are done, the app is for study only.

## The numbers and the page, screens build 5

| Test | Result |
|---|---|
| Numbers, checks, words, chart, drawing, saved work, project record | 83 of 83 passed |
| The page in a real browser: 12 screen sizes, large text, keyboard, finger, contrast, 3D, report, saved work | 42 of 42 passed |
| Second opinion: another program in another language, 900 random systems (seeds 20261228, 1 and 2) | None different. Largest gap 0.0136% |
| 36 faults put in on purpose, one at a time | A test noticed all 36 |

The first three ran on the builder's computer and on GitHub's. The last one ran on the builder's computer only.

## The app on Android

GitHub runs 52311961633 and 52311961678, commit `d1daa7b9`. Android 15 was tested three times, each time on a fresh emulator. All three gave the same result.

| What was done | Part of `emulator_test.py` | Android 11 | Android 15 |
|---|---|---|---|
| Opens with no network. DN50 helps. The work survives a restart | `first_use_without_network` | Passed, flat drawing | Passed, 3D building |
| The phone's own print screen and share sheet open | `report_print_and_share` | Passed | Passed |
| Text at 200%, and the phone on its side | `large_text_and_sideways` | Passed | Passed |
| The phone kills the page. The app comes back with the same numbers | `the_phone_stops_the_drawing` | Passed | Passed |
| A tampered update is refused, a broken one is taken back, a good one arrives and stays | `updates` | Passed | Passed |
| GitHub serves exactly this build | `live_source` | Passed | Passed |

Android 9: `old_phone` passed. Its web engine is from 2018 and cannot run the page, so the app says what to update.

### Why Android 15 took several tries

- The emulator, the program that plays the phone, stopped again and again. Where its end was recorded, it had crashed by itself: "Segmentation fault", code 139.
- The way the emulator draws makes the difference. With the older drawing mode it stopped in 6 of the last 9 runs. With the newer one, which its makers advise, it stopped in none of 11. Android 15 is now tested with the newer one.
- In the newer mode the test at first did not get back to the top of the page. The page was not at fault: the test made four finger swipes and did not look whether that was enough. Now it looks.
- Nothing in the app was changed for this. A real phone draws with its own graphics chip, so only a real phone can show how the 3D building runs there.

## Code review

The builder's own review of the whole branch on 2026-12-28 found seven faults that matter. Each was first shown by a failing test and then repaired: unreadable saved work was overwritten without a word; the project record called tests passed before they had run; the report could call a sample the user's own number; saving under a used name and opening saved work threw work away without a word; Auto said that a size fits while the suction was over its limit; damage in a system that was not on screen went unsaid. No second AI provider and no engineer has reviewed the code.

## Not tested

- On a real phone. The founder's phone comes first.
- The exact APK file that the founder received. GitHub builds its own from the same files, with another test key.
- By a licensed engineer or master plumber: formulas, limits and words.
- With a screen reader used by a person. The emulator test reads the names of the parts, no more.
- By a second AI provider: the `codex` command is not installed on the builder's computer.

## Known limits

- On a phone lower than about 690 px, a warning under the building needs a short scroll.
- A web engine older than about 2020 cannot run the page. It gets a message. The 3D building needs an engine from late 2021; older ones get the flat drawing.
- Pump efficiency follows an assumed hill through the best point. The app says so.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[Projects/Projects_Master_Index|Projects Master Index]] → [[Projects/Active/FEIS-Live-Simulator/README|FEIS Live Simulator]] → this report
