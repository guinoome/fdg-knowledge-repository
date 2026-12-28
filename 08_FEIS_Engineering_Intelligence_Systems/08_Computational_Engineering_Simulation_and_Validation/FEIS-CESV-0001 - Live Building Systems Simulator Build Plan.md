---
id: FEIS-CESV-0001
title: FEIS Live Building Systems Simulator - Build Plan (pumps, pipes, ducts, air conditioning)
status: IN PROGRESS - founder approved the water screen on 2026-12-28; test build on a branch, not reviewed by an engineer, not released
owner: FEIS
parent: FEIS-CESV-0000
created: 2026-12-28
decision_class: exploratory and feasibility only
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
independent_review: pending
engineer_review: pending
tags: [feis, simulator, pump, piping, duct, hvac, android, offline]
---

# FEIS Live Building Systems Simulator: build plan

> **In one line:** an offline phone app where you move a slider on a cut-open 3D building and see at once how the water, the air and the cooling change, with every number coming from formulas we have tested.

> **Update, 2026-12-28.** The founder said: "yes, start building the water screen." That allows steps 1 and 2 of section 9 only. A test build of the water screen is on the branch `claude/feis-live-simulator`: [app folder](https://github.com/guinoome/fdg-knowledge-repository/tree/claude/feis-live-simulator/Projects/Active/FEIS-Live-Simulator), [test report](https://github.com/guinoome/fdg-knowledge-repository/blob/claude/feis-live-simulator/Projects/Active/FEIS-Live-Simulator/docs/TEST_REPORT.md), [what the FDG intelligence systems gave](https://github.com/guinoome/fdg-knowledge-repository/blob/claude/feis-live-simulator/Projects/Active/FEIS-Live-Simulator/docs/INTELLIGENCE_USED.md). **Result, 2026-12-28:** every automatic test passes, also the app on Android 9, 11 and 15. Still open: a trial on a real phone and a check by a licensed engineer or master plumber. Step 2 is not finished until it works on the founder's phone. No engineer has checked it. Air, cooling and the linked building each wait for the founder's go, and "plumbing app first" (kept on 2026-12-27) stands for everything else.

![Sample screen of the roof tank pump, before and after changing the pipe size](assets/FEIS-CESV-0001-sample-pump-screen.png)

*Sample screen, not the app yet. The numbers are calculated; the pump is a made-up sample. The final app shows a real 3D model you can turn.*

## 1. The idea

Most tools treat pumps, pipes, ducts and cooling as separate calculators. In a building they are one chain: more people means more heat, more air, a bigger duct, more chilled water, a bigger pipe and more pump power. The simulator keeps that chain in one model, so one slider moves everything after it.

Worked out for this plan, one 120 m² office floor:

| People | Cooling needed | Supply air | Main duct, 300 mm high | Chilled water | Pipe |
|---|---|---|---|---|---|
| 12 | 16.7 kW (4.8 TR) | 827 L/s | 550 × 300 | 0.72 L/s | DN32 |
| 20 | 20.9 kW (5.9 TR) | 871 L/s | 600 × 300 | 0.90 L/s | DN32 |
| 40 | 31.4 kW (8.9 TR) | 981 L/s | 650 × 300 | 1.35 L/s | DN40 |

From 12 to 40 people the cooling almost doubles (+88%), but the supply air grows only 19%, because most of the extra load is fresh air and moisture. Separate calculators hide that. A linked model shows it.

*Limits used in the table: duct 0.8 Pa/m and 7 m/s at most, supply air at 13 °C; steel pipe 1.5 m/s and 4 m per 100 m at most, chilled water warming by 5.56 °C. The office itself is described in section 7.*

## 2. What the samples taught us

The founder shared 11 screenshots of other people's tools and posts. We use them for ideas only. No text, drawing, code, logo or layout is copied.

| Idea worth learning from | What we do with it |
|---|---|
| Few inputs, in steps, with presets | Three sliders on screen; the rest under "More" |
| A 3D model in the middle that turns and opens up | A cut-open building made from the same numbers |
| Parts coloured by how hard they work, with a legend | Colour for speed, always with words and a legend |
| Checks beside the model: need, limit, result | The same, plus one verdict that names the failing check |
| Full computation and a printable report | "Show steps" and a report from version 1 |
| "This or that" side by side with moving flow | Compare mode, with flow we calculate ourselves |
| Quick duct sizing that checks the space | A fit check against the ceiling space |
| Works offline, no account | The same |

Four weak points to avoid: an overall "fail" while every visible check says pass, two different quantities under one label, the word "safe", and AI-made flow pictures shown as if they were results.

## 3. What version 1 does

Four screens, built in this order. Each one is useful alone.

| Screen | You change | You see |
|---|---|---|
| **1. Water** | Pipe size, pump speed, valve, lift, three points from the pump maker's curve | Flow, head, water speed, power, cost per m³, time to fill the tank, where pump and pipe agree, suction check |
| **2. Air** | Airflow, duct size, ceiling space, type and number of turns | Air speed, pressure lost, fan power, whether it fits, moving air in the turn |
| **3. Cooling** | Room, windows, people, lights, outside weather, AC size | Where the heat comes from, supply air, room temperature and humidity through the day |
| **4. Building** | People, hours, set temperature | The whole chain at once, and the running cost per day |

Presets for the water screen: roof tank, booster to the top tap, and closed chilled water loop. The last one teaches a common mistake: in a closed loop the building height does not count.

**Not in version 1:** fire protection, drainage, gas, refrigerant pipes, electrical and structural design, BIM or CAD import, permit documents, price lists and brand catalogues.

## 4. Rules every screen follows

| No. | Rule |
|---|---|
| R1 | Only three results: **Within limit, Over limit, Not checked**. Never "safe" or "approved". |
| R2 | One verdict on top, and it names the check behind it. If a check is missing, the verdict cannot be green. |
| R3 | No hidden defaults. Sample values are marked "sample". An empty field asks. Zero is a real value. |
| R4 | If nothing fits, say so. Never offer the largest size as if it fits. |
| R5 | A pump that cannot lift the water shows zero flow and how many metres are missing. A shut valve is a different message. |
| R6 | Missing maker data (NPSH needed, efficiency) gives "Not checked" or "Not calculated", never a guess. |
| R7 | One label means one quantity, with its unit. Pressure and head are never mixed. |
| R8 | Every number opens to its formula, inputs, source, and "checked by an engineer: yes or no". |
| R9 | The moving picture never supplies a number for design. |
| R10 | Every report says it is for study and first sizing, and that a licensed engineer or master plumber decides. |

R3 to R7 come from real faults found in an older FDG tool, such as pump power 57% too low because pressure was used as head: [[22_FDG_Audit_Intelligence_System/04_Engineering_Audit/FAIS_ENGINEERING_CRITICAL_FINDINGS_2026-09-30|engineering critical findings]].

**Screen behaviour**

- Phone first (360 to 430 px wide), one hand, buttons at least 48 px. On a computer the model and the checks sit side by side.
- Every slider also has a typed value and step buttons. Changing one keeps the old line in grey, so before and after can be compared.
- Movement can be paused, and starts still when the phone has animations switched off.
- The app opens on a finished sample, never on an empty page.
- Each screen handles: empty field, wrong value, nothing fits, valve shut, not checked, failed save, and a phone that cannot show 3D (it gets a flat cut-open drawing like the sample above).
- Work is saved on the phone. No account, no upload, no tracking. English first, Tagalog later.

## 5. The numbers

One small calculation engine, with no screen code in it, does all the maths. The [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0003 - Engineering Formula Library|FEIS formula library]] and the FEIS HVAC & MEP Library (branch `claude/feis-mpr-build`, not on main yet) stay the reference, and the engine is tested against them on every build.

| Part | Method | Reference |
|---|---|---|
| Pipe friction | Darcy-Weisbach with Colebrook; 64/Re below Re 2,300; "uncertain" shown from 2,300 to 4,000 | PLB-013 to 016 |
| Pipe fittings | K × speed head | PLB-017; K values from the minor loss table in the [EPANET 2.2 manual](https://github.com/USEPA/EPANET2.2/blob/master/User_Manual/docs/3_network_model.rst) |
| Pump line | H = A − B·Q^C through three points of the maker's curve | EPANET 2.2 manual, three-point curve |
| Pump speed | Flow, head and power follow speed, speed² and speed³ | PMP-006 to 008 |
| Working point | Where the pump line meets the pipe line | Solved step by step; PMP-010 for the simple case |
| Power, suction | Water power ÷ efficiency; NPSH available | PMP-003, PMP-005 |
| Duct friction and turns | Darcy-Weisbach, equal round size, C × speed pressure | MEC-006, MEC-007, library item 12 |
| Room heat | Walls, roof, glass, sun, people, lights, equipment, fresh air | Library item 16 |
| Moist air, chilled water | Saturation pressure, humidity ratio, enthalpy, Q ÷ (c·ΔT) | MEC-003 to 005, MEC-011 |
| Room through the day | Two parts: the air, and the heavy walls and floors | New for this app; needs an engineer's review |

**Known gaps, to be closed before the screen that needs them:**

1. No loss value with a source yet for turning vanes, tees and Y-branches. Until then the app says "Not calculated".
2. No Philippine design weather data with a source. The 34 °C and 60% used here are sample values.
3. The valve rule (K = 10 ÷ opening²) is a placeholder. Real valves need the maker's data.
4. The room screen needs a daily sun and temperature curve. With the peak-hour sun held on all day, an uncooled room climbs to 58 °C, which is not a real day.
5. No engineer has reviewed any of this yet.

## 6. The moving air

![Our own airflow trial of a square corner, a corner with vanes and a smooth bend](assets/FEIS-CESV-0001-duct-turn-trial.png)

For this plan we wrote and tested a small airflow simulation that is light enough to run live. Our own program calculated the picture. It is not copied, and no image generator drew it.

| Check | Result |
|---|---|
| Against the exact answer for smooth flow between two plates | 0.7% off |
| Air in equals air out | Within 0.2% |
| Speed in a browser slowed down 6 times (32 cells across the duct) | 367 steps a second, enough for smooth movement. Not yet tried on a real phone. |
| Pattern after the turn | Air runs backward over 19% of the width at a square corner, 9% with vanes, 3% in a smooth bend |
| Pressure loss | **Not reliable.** On one grid it said vanes lose more than a bare corner, on a finer grid less. This is why rule R9 exists. |

The picture also runs at a much lower Reynolds number (about 700) than a real duct (about 100,000). It teaches the pattern. The tested formulas give the numbers.

**For the builder, the settings that worked:** D2Q9 lattice Boltzmann, regularised collision, Smagorinsky constant 0.17, inlet speed 0.08, viscosity 0.004 × (cells across ÷ 32), fixed-pressure outlet (anti-bounce-back), a calming zone one duct width long before the outlet, and an inlet that absorbs pressure waves.

**What failed:** an outlet rule without the speed-squared term (broke near step 560), no calming zone (broke near step 4,250), two-relaxation-time collision (stripes at the inlet), and a plain inlet (a false wave, with speed swinging between 65% and 122% of the average).

## 7. Test answers the app must reproduce

Tolerance 0.5% unless stated. Every number in these tables was worked out twice, by separate programs.

**Water sample:** water 28 °C, with density and viscosity from the library; g 9.80665 m/s²; lift 13 m; pipe 28 m, roughness 0.15 mm; inside diameters DN25 26.6, DN32 35.1, DN40 40.9, DN50 52.5, DN65 62.7 mm; K values: entrance 0.5, two gate valves 0.4, swing check 2.5, six elbows 5.4, exit 1.0, control valve 10 ÷ opening²; pump points (0 L/s, 23 m), (2.0, 18.5), (3.5, 9.5); pump efficiency 0.55 × (1 − (1 − Q ÷ 2.2)²), with 2.2 scaled by pump speed; motor 80%; ₱12 per kWh; suction pipe 1.5 m with K 1.6; tank water 0.2 m above the pump; speed limit 1.5 m/s.

| Test | Change | Expected |
|---|---|---|
| W1 | DN40, everything open | 2.086 L/s, 18.11 m, 1.59 m/s, 0.841 kW. "Over limit: water speed" |
| W2 | DN50 | 2.591 L/s, 15.52 m, 1.20 m/s, 0.922 kW. "1 check missing: suction" |
| W3 | DN40, pump speed 80% | 0.853 L/s, 13.88 m |
| W4 | DN40, pump speed 75% | No flow, 0.06 m short. The lowest speed that lifts is 75.2% |
| W5 | DN40, valve 25% open | 1.215 L/s, 21.31 m |
| W6 | Valve shut | No flow, "Valve shut", not "pump too small" |
| W7 | DN50, NPSH needed 2.5 m typed in | 10.01 m available. "Within your limits" |
| W8 | DN40, tank water 8 m below the pump, NPSH needed 2.5 m | 1.64 m available. "Over limit" names suction as well as water speed |
| W9 | Auto-size, limit 1.5 m/s | DN50 |
| W10 | Auto-size, limit 0.8 m/s | "None of DN25 to DN65 fits." DN65 gives 0.90 m/s |
| W11 | Lift left empty | Asks for the lift, shows no result |
| W12 | Lift typed as 0 | Accepted: 3.183 L/s, 11.80 m |
| W13 | Closed loop, building height changed | Pump head does not change |

**Air**

| Test | Input | Expected |
|---|---|---|
| A1 | 500 L/s in a 315 mm round duct, 20 m, 20 °C | 6.42 m/s, 29.2 Pa |
| A2 | 1,000 L/s, 0.8 Pa/m, 7 m/s at most, 300 mm high at most | 500 mm round or 650 × 300 |
| A3 | The same, 200 mm high at most | 1050 × 200, with a warning that the duct is too flat (5.3 to 1) |
| A4 | One turn at 6 m/s, 20 °C | 26.0 Pa square corner (C 1.2), 5.4 Pa smooth bend (C 0.25) |
| A5 | Turning vanes, tee or Y-branch | "Not calculated: no value with a source yet" |
| A6 | 300 mm duct, 25 mm insulation all round, 320 mm ceiling space | "Does not fit: 30 mm short" |

**Cooling sample:** office floor 120 m²; outside wall 60 m², U 2.2, 6 K extra for sun; glass 18 m², U 5.7, SHGC 0.6, sun 400 W/m²; lights 8 W/m²; equipment 2,000 W; each person 75 W sensible, 55 W latent and 10 L/s of fresh air; outside 34 °C and 60%; inside 24 °C and 55%; supply air 11 K cooler than the room.

| Test | Input | Expected |
|---|---|---|
| C1 | 12 people | 16.71 kW, 827 L/s |
| C2 | 40 people | 31.40 kW, 981 L/s |
| C3 | 0 people | 10.42 kW, 761 L/s, no moisture load |
| C4 | Room through the day | Heat in, heat removed and heat stored balance within 0.01% |
| C5 | AC off, inputs held constant (maths check only) | Settles at 57.99 °C, the same as the hand balance |
| L1 | Building screen, 12 then 40 people | The table in section 1 |

**For the whole app:** the library's own published answers still match; the [`calculator-trap-cases.json`](../03_Digital_Construction_Knowledge_Library/Open_Library/data/calculator-trap-cases.json) mistakes are all caught; it works with the network off and makes no network request; it is usable at 360, 390 and 1366 px, at 200% text size, by keyboard and by screen reader.

## 8. How we build it

| Way | Good | Not so good |
|---|---|---|
| **A. One offline web app inside our Android wrapper (chosen)** | Same app on phone and computer; free 3D library; our wrapper already makes APKs with in-app updates; the airflow already runs this way | 3D speed depends on the phone |
| B. Inside the FEIS plumbing app | Ten live drawings exist there | No 3D there today; would delay an app that is waiting for its phone test and plumber's check |
| C. A game engine | Best 3D | Large install and app size, new tools to learn, more than we need |

**Parts:** engine (maths only) → checks (limits and verdict) → 3D model, chart and moving air → screens → saved work and report → Android wrapper. The drawing is made from the numbers: pipe thickness, colour and movement come from the engine, never from an artist's guess.

**Tools:** plain JavaScript, [three.js](https://github.com/mrdoob/three.js) for 3D, our own code for the airflow, Node's built-in test runner, and the FBPOIS Android wrapper (branch `claude/project-thread-e3769a`). The numbers load first and the 3D after, as the [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/03_FDG_Premium_Experience_Design_and_Implementation_Mandate|FPIS experience mandate]] asks.

**Targets, to be measured on a real phone:** new numbers within 0.1 s of moving a slider, first screen within 3 s, moving air at 30 pictures a second.

## 9. Order of work

| Step | Work | Finished when |
|---|---|---|
| 0 | Before any code: founder's "start", workstation P0, [[03_Agentic Framework/FDG_PROJECT_START_SKILLS_SECURITY_GATE_2026-10-25\|project-start gate]], screen-design gate, OK to download three.js | Receipts recorded |
| 1 | Water engine and its tests, no screen | W1 to W13 pass and the library comparison matches |
| 2 | Water screen with 3D, chart, checks, steps and report | Works on the founder's phone; corrections done |
| 3 | Air engine, moving air, duct screen | A1 to A6 pass; phone speed measured |
| 4 | Room cooling | C1 to C5 pass; weather source agreed |
| 5 | Linked building | L1 passes; one slider updates the whole chain |
| 6 | Engineer's and master plumber's review | Their written corrections are in and re-tested |
| 7 | Public or paid release, only if wanted | [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate\|FLIS-0602]] and the [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack\|FSIS-0803]] checks that apply |

## 10. First build card

In the [[20_FPJIS_FDG_Project_Intelligence_System/26_Implementation_Packages/FPJIS-LITE-001 - One Page Legacy Agent Build Card|FPJIS-LITE-001]] format. **Status: approved by the founder on 2026-12-28 for steps 1 and 2.**

| No. | Builder needs | Fill |
|---|---|---|
| 01 | TASK | FEIS-SIM-001, the water engine and roof tank screen (steps 1 and 2) |
| 02 | GOAL | When the user changes pipe size, pump speed, valve or lift, the model, chart, numbers and verdict all change at once and agree with each other |
| 03 | CURRENT SOURCE | This plan on `main`; HVAC library on `claude/feis-mpr-build` at `11432dee`; wrapper on `claude/project-thread-e3769a` at `5b65489e`. Pin all three again at the start |
| 04 | FILES | **EDIT:** new folder `Projects/Active/FEIS-Live-Simulator/` only. **READ ONLY:** the libraries, trap cases and wrapper. **NEVER TOUCH:** the plumbing app and other sessions' branches |
| 05 | REQUIRED BEHAVIOR | Section 3 screen 1, all of section 4, the water rows of section 5 |
| 06 | BUILD STEPS | 1 engine with tests, 2 checks and verdict, 3 chart, 4 cut-open 3D model, 5 sliders and typed values, 6 steps, report and saved work, 7 offline build and APK |
| 07 | PASS TESTS | W1 to W13 and the whole-app tests in section 7, run by command, plus browser tests at 360, 390 and 1366 px |
| 08 | DO NOT DO | No air or cooling screen yet, no invented coefficients, no copied tables, no brand data, no accounts, no publishing |
| 09 | STOP AND REPORT IF | A test answer cannot be reproduced, a value has no source, or a file outside the folder must change |
| 10 | RETURN | Files changed, commit, commands with real results, phone screenshots, open gaps, next allowed step |

## 11. Law and licences

- Copy no tables from ASHRAE, SMACNA, PSME, the plumbing code or other paid books, and no maker's catalogue without permission. The user types the pump points from the maker's sheet they already have.
- Free parts whose licences were read on 2026-12-28, all MIT: three.js, PsychroLib, the EPANET engine, the `epanet-js` toolkit, CoolProp and fluids. Version 1 needs only three.js. Its licence text goes in the About screen. The separate EPANET-JS app repository has two licences, so do not use it without reading further.
- The app gives study and first-sizing results. It does not sign, approve or replace a design by a licensed professional.
- Collaborator limits: [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]].

Free pump-curve simulators already exist online, for example [Homo Deus Lab](https://homo-deus-lab.pages.dev/lab/hydraulics/pump-curve/), [Engineers Universe](https://engineersuniverse.com/labs/engineering/pumps-fluid/pump-curve) and [Instrumentation and Control](https://instrumentationandcontrol.net/pump-simulator.php). In one search on 2026-12-28 we found none that links pumps, pipes, ducts and cooling in one building. That is a first look, not proof that none exists.

## 12. Still needed

| What | From whom |
|---|---|
| "Start" for the water screen: given on 2026-12-28. "Start" for each later screen: open | Founder |
| Trial of the water screen on a real phone | Founder |
| Review of the water formulas and limits | Licensed master plumber or mechanical engineer |
| Review of the duct, cooling and room formulas | Licensed mechanical engineer |
| Loss values for vanes, tees and Y-branches, with a source we may use | Research, before step 3 |
| Philippine design weather with a source we may use | Research, before step 4 |
| Final name. "Live Building Systems Simulator" is a working name | Founder, after a name check |

## 13. What was run for this plan (2026-12-28)

- A trial engine was compared with the FEIS HVAC & MEP Library: 108 published answers, 0 different.
- Every number in section 7 and the table in section 1 was worked out again in a second program that shares no code with the first and uses a different vapour-pressure formula. All agreed.
- The room model balanced its heat, and halving the time step changed the final temperature by 0.00001 K.
- The airflow trial gave the results in section 6, after five faults were found and fixed.
- **Not done:** no engineer's review, no test on a real phone, no review by a second AI provider, and no 3D model yet. The trial code is throwaway, so it is kept on the founder's computer and not in this repository.

This plan is the bounded Phase 1 pilot described in [[08_FEIS_Engineering_Intelligence_Systems/08_Computational_Engineering_Simulation_and_Validation/FEIS-CESV-0000 - Computational Engineering Simulation and Validation Architecture|FEIS-CESV-0000]]. Calculator rules stay with [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-006_ENGINEERING_CALCULATION_ENGINE_MODULE_STANDARD|FEIP-STD-006]].

## Knowledge path

[[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS Master Index]] → [[08_FEIS_Engineering_Intelligence_Systems/08_Computational_Engineering_Simulation_and_Validation/FEIS-CESV-0000 - Computational Engineering Simulation and Validation Architecture|FEIS-CESV-0000]] → this plan.
