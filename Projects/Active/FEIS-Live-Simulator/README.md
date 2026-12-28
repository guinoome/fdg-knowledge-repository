---
title: FEIS Live Simulator
status: TEST BUILD - not reviewed by an engineer, not released
owner: FEIS
created: 2026-12-28
project: FEIS-SIM-001
---

# FEIS Live Simulator

Move a slider on a cut-open building and see at once how the water, the pump and the pipe change. This is the first of four planned screens: **water**, with a roof tank, a booster to the top tap and a chilled water loop. Air, cooling and the whole building come later, each after the founder's go.

It is for study and first sizing. It does not sign, approve or replace a design. **No engineer has checked the formulas yet**, and the app says so at every step.

## Use it

- **On a phone:** install the test APK. It works with no network. New screens arrive by themselves.
- **On a computer:** serve the `web` folder and open it, for example `python -m http.server 8000 --directory web`, then `http://localhost:8000`.

## Check it

| What | Command, from this folder |
|---|---|
| Numbers, checks, words, drawing, saved work, project record | `node --test tests/*.test.mjs` |
| Second opinion: another program, another method, 300 random systems | `python tests/second_opinion.py 1` |
| The page in a real browser | `node tests/browser.mjs [part of a test's name]` (set `PLAYWRIGHT_CORE` and `CHROMIUM`, see `tests/serve.mjs`). `SLOW=8` plays a slow computer |
| The app on Android 9, 11 and 15 | GitHub runs `.github/workflows/feis-live-simulator.yml` on every push |

Results: [[Projects/Active/FEIS-Live-Simulator/docs/TEST_REPORT|test report]].

## Change it

1. Change files under `web/`. Write the failing test first.
2. Run `python android/make_bundle.py "what changed"`. Without this stamp phones never see the change, and the check on GitHub fails.
3. Build the app when `android/` changed: `python android/build_apk.py OUTDIR KEYSTORE PASSWORD_FILE`. Keys and passwords never go into this repository.

| Folder | What is in it |
|---|---|
| `web/src/engine/` | Formulas, checks, verdict and worked steps. No screen code |
| `web/src/view/` | The building, from the numbers: layout, flat drawing, 3D |
| `web/src/ui/` | The screen |
| `web/vendor/three/` | three.js 0.187.0, MIT, unmodified |
| `android/` | The app around the page, its build, updates and emulator test |
| `tests/` | Everything that proves it |

## Read more

- [[08_FEIS_Engineering_Intelligence_Systems/08_Computational_Engineering_Simulation_and_Validation/FEIS-CESV-0001 - Live Building Systems Simulator Build Plan|Build plan for all four screens]]
- [[Projects/Active/FEIS-Live-Simulator/docs/PLAN-FEIS-SIM-001|Plan of the water screen]]
- [[Projects/Active/FEIS-Live-Simulator/docs/INTELLIGENCE_USED|What the FDG intelligence systems gave]]
- `fpjis-manifest.yaml`: every requirement, how it is accepted, and its test
- [[Projects/Active/FEIS-Live-Simulator/docs/P0_RECEIPT|Start receipt]]: tools checked, approvals, next allowed step

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[Projects/Projects_Master_Index|Projects Master Index]] → this app
