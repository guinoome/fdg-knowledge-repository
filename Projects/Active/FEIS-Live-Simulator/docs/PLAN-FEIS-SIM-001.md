# FEIS-SIM-001: water screen, implementation plan

> **For agentic workers:** use superpowers:executing-plans, task by task. Steps use checkboxes. Founder's start: 2026-12-28, "yes, start building the water screen", with the download of three.js.

**Goal:** when someone changes the pipe size, pump speed, valve or lift, the 3D building, the chart, the numbers and the verdict change together and agree.

**Architecture:** a maths engine with no screen code feeds four readers: the checks, the worked steps, the chart and a layout in metres. The layout is drawn twice from the same data: in 3D, and as a flat cut-away for phones without 3D, for the first moment on screen, and for the printed report.

**Tech stack:** plain JavaScript modules, three.js 0.187.0 (MIT, two files, unmodified), Node's test runner, Python for the second opinion, the FBPOIS Android wrapper adapted.

**Spec:** `08_FEIS_Engineering_Intelligence_Systems/08_Computational_Engineering_Simulation_and_Validation/FEIS-CESV-0001 - Live Building Systems Simulator Build Plan.md`, sections 3 (screen 1), 4, 5 (water rows), 7 (W1 to W13 and the whole-app tests). What the other FDG systems added is in `INTELLIGENCE_USED.md`.

## Global constraints

- Three results only: **Within limit, Over limit, Not checked**. Never "safe" or "approved". No green verdict while a check is missing.
- No hidden defaults. Sample values say "sample". An empty field asks. Zero is a real value.
- One label, one quantity, one unit. Pressure and head are never mixed.
- Phone first, 360 to 430 px. Touch targets at least 48 px. At most three controls visible, the rest under "More".
- Works with the network off. The page makes no network request. No account, upload or tracking.
- Movement can be paused, and starts still when the phone has animations switched off.
- Pipes, valves and pump are drawn larger than life, and the screen says so.
- No code tables, no maker's catalogue, no brand names.
- Files end lines with LF, or the update checksums fail.

## Review focus

1. `1,000` typed as a thousand, `13 m` typed with its unit, `13,5` typed with a comma: the first two are understood, the third asks. (Task 2)
2. Lift larger than the whole pipe: blocked with the reason. (Task 2)
3. Pump points out of order, or a head that rises with flow: blocked with the reason. (Task 1)
4. Saved work that is damaged or from another version: the sample opens and the screen says why. (Task 4)
5. Phone turned sideways, or text at 200%: nothing is cut off or unreachable. (Task 5)

## Files

| File | Job |
|---|---|
| `web/src/engine/water.js` | Water, pipe, pump and suction formulas |
| `web/src/engine/model.js` | Inputs, samples, solving, checks, verdict, auto-size |
| `web/src/engine/steps.js`, `web/src/engine/text.js` | Worked steps: formula, numbers, source; how numbers are written |
| `web/src/view/layout.js` | Numbers to shapes, in metres |
| `web/src/view/flat.js`, `web/src/view/scene3d.js`, `web/src/view/look.js` | The two drawings, and the colours and speeds both use |
| `web/src/ui/{app,stage,controls,results,chart,sheets,report,store,words,dom}.js` | The screen |
| `android/` | Wrapper, build and bundle scripts, emulator test |
| `tests/` | Everything below |

## Task 1: water engine

**Interfaces, produces:** `pipe({flow, bore, length, roughness, temp, k}) → {speed, re, factor, regime, friction, fittings, total}` with `regime` one of `still, laminar, uncertain, turbulent`; `fitPump([[0,h0],[q1,h1],[q2,h2]]) → {a, b, c, maxFlow} | null`; `pumpHead(curve, flow, speed)`; `pumpEfficiency(best, flow, speed)`; `workingPoint(curve, speed, systemHead) → {flow, head} | {short}`; `suctionHead({altitude, temp, level, loss})`; `density, viscosity, vapourPressure, airPressure, toHead, toKpa`. Units: L/s, mm, m, °C, kPa; efficiency and speed from 0 to 1.

- [x] `tests/engine.test.mjs` fails: published answers of the FEIS HVAC & MEP Library (friction, power, suction) within 1e-6; CORE R01 (500 gpm, 100 psi, 80% gives 36.46 hp); rising heads, equal flows or a first flow that is not 0 give `null`; no lift gives `short`.
- [x] Write `water.js`; the tests pass; commit.

## Task 2: model, checks and verdict

**Interfaces, consumes:** Task 1. **Produces:** `SYSTEMS` (`tank`, `tap`, `loop`), `FIELDS`, `sample(system)`, `solve(state) → {status, values, checks, verdict, problems}` with `status` one of `ask, wrong, off, shut, short, ok`; `check = {id, name, have, limit, unit, result, note}`; `verdict = {kind, title, detail, action}`; `autoSize(state) → {size} | {size: null, why}`; `readNumber(text) → {value} | {empty} | {wrong}`.

- [x] `tests/model.test.mjs` fails: W1 to W13 with their exact numbers and words; R04 (zero is not empty); R05 (negative, not a number, efficiency of 0 or above 100% are refused); R06 and R13 (one finding never hides another); R07 (nothing fits); R09 (suction without the maker's value is Not checked); review focus 1 and 2.
- [x] Write `model.js` and `steps.js`; the tests pass.
- [x] `tests/second_opinion.py`: a separate program, other solving method, 300 random cases across the three systems, within 0.1%. Commit.

## Task 3: layout and the flat drawing

**Interfaces, consumes:** `solve`. **Produces:** `layout(system, inputs) → {route, floors, size, dimension, notes, …}`; `lookOf(result, inputs) → {speed, colour, flowing, pump, valve, …}`; `drawFlat(layout, look, view) → svg text`.

- [x] `tests/layout.test.mjs` fails: for the tank sample the drawn route is 28.0 m long, ends 13.0 m above the source water and turns 6 times; changing only the pipe size changes only the thickness; a very long pipe is shortened in the drawing and says so.
- [x] Write both files; the tests pass; commit.

## Task 4: the screen

**Interfaces, consumes:** Tasks 1 to 3. **Produces:** the page, `window.SIM.back()` for the phone's back button, `store` (`recall, keep, list, save, open, remove, restore`).

- [x] `tests/browser.mjs` fails: opens on the finished sample with the verdict of W1; DN50 gives W2; typing 2.5 for NPSH gives W7; the valve at 0 says "Valve shut"; an empty lift asks; "before" stays in grey; Auto-size picks DN50; the work is still there after a reload; damaged saved work and a full memory both say so; no request leaves the page.
- [x] Write the page, chart, checks, steps, report and saved work on the flat drawing first; the tests pass; commit.

## Task 5: the 3D building

**Interfaces, consumes:** `layout`. **Produces:** `createScene(canvas, {onView, onLost, onSlow, still}) → {show(layout, look), resize(view), project(point), turn(azimuth, elevation), zoom(by), home(), pause(on, asked), seen(on), turned, travelled, dispose()}`.

- [x] Browser tests fail: 3D loads after the numbers; water moves at the calculated speed and stands still when paused, shut or off; the page still works with 3D switched off or lost; 360, 390 and 1366 px, sideways, 200% text, keyboard only, reduced motion.
- [x] Write `scene3d.js`; compare pictures with the approved sample; the tests pass; commit.

## Task 6: Android app and evidence

- [x] Adapt the wrapper: own package name, no camera or photo parts, print to PDF, share, screen updates from this branch or `main`, unchanged files reused instead of downloaded again.
- [ ] Emulator test on GitHub (Android 11 and 15): opens offline, W1 on screen, DN50 gives W2, survives a restart.
- [ ] Build the test APK on the PC, record results in `TEST_REPORT.md` and `fpjis-manifest.yaml`, update FEIS-CESV-0001.
