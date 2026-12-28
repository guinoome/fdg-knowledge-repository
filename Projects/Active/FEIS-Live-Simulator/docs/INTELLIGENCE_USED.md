---
title: What the FDG intelligence systems gave the FEIS Live Simulator
status: DRAFTED
owner: FEIS
created: 2026-12-28
project: FEIS-SIM-001
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
---

# What the FDG intelligence systems gave this app

The founder asked for this on 2026-12-28: "tap to our different FDG knowledge intelligence, maybe they can help, especially project intelligence." This page says what each system gave, what it changed in the app, and where that is proven. It follows the [[20_FPJIS_FDG_Project_Intelligence_System/27_Intelligence_Consultation_Blueprints/Intelligence_Consultation_Blueprint|Intelligence Consultation Blueprint]].

## Project intelligence (FPJIS): how it was built

| What FPJIS says | What it changed here |
|---|---|
| [[20_FPJIS_FDG_Project_Intelligence_System/35_Core_Completion_and_Roadmap/02_Module_Roadmap_and_Finished_Session_Standard\|One user goal, one complete workflow]] | One finished water screen, from first touch to printed report, instead of four half-finished screens |
| [[20_FPJIS_FDG_Project_Intelligence_System/35_Core_Completion_and_Roadmap/17_Requirements_View_Compilation_and_Agent_Acceptance_Standard\|One record that links source, requirement, acceptance, code, test and evidence]] | `fpjis-manifest.yaml`: 19 requirements, 44 acceptance points, each with its test |
| [[20_FPJIS_FDG_Project_Intelligence_System/35_Core_Completion_and_Roadmap/10_Requirement_Implementation_Evidence_Manifest_Contract\|A future checker should find gaps in that record]] | The checker now exists: `tests/manifest.test.mjs`. It refuses a requirement without proof, a proof without a test, a test without a requirement, and "passed" without evidence |
| [[20_FPJIS_FDG_Project_Intelligence_System/20_Testing_Blueprints/Testing_Blueprint\|A planned test is not passing evidence]] | Four points say `NOT_RUN` with the reason, and two of them keep the app closed for release |
| [[20_FPJIS_FDG_Project_Intelligence_System/35_Core_Completion_and_Roadmap/16_Exist_First_Enhance_by_Traceable_Patches_Standard\|Exist first, then improve by small traceable patches]] | A working screen first. Every later fault was first shown by a failing test, then repaired |
| [[20_FPJIS_FDG_Project_Intelligence_System/35_Core_Completion_and_Roadmap/04_Nonfunctional_Experience_and_Accessibility_Standard\|Every screen needs its empty, wrong, offline and recovery states]] | Empty field, wrong value, valve shut, pump off, pump too weak, damaged work, full memory, no 3D, slow phone |
| [[20_FPJIS_FDG_Project_Intelligence_System/35_Core_Completion_and_Roadmap/19_Critical_Runtime_Patching_and_Graceful_Continuity_Handover_2026-10-24\|Keep working when a part fails, and say so]] | Flat drawing when 3D fails, and an update that cannot start is taken back by itself |

### Reuse decisions

| Part | [[20_FPJIS_FDG_Project_Intelligence_System/32_Reusable_Blueprint_Library/Reuse_Blueprint\|Decision]] | Reason |
|---|---|---|
| three.js 0.187.0 (MIT) | REUSE_UNCHANGED | Two files, not modified, licence readable in the app |
| Formulas of the FEIS HVAC and MEP Library | EXTEND | Written again for the page, tested against the library's published answers, joined into one system |
| Android wrapper of the FBPOIS pre-opening app | SPECIALIZE | Camera and photo parts left out. Printing, sharing, flat-drawing rescue and update roll-back added |
| Other people's screens from the sample images | REJECT_FOR_THIS_PROJECT | Ideas only. No text, drawing, code or layout was copied |

## The other systems: what goes in it

| System | What it told us | What it changed in the app |
|---|---|---|
| **FEIS** (engineering) | [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0003 - Engineering Formula Library\|Formula library]] with a number for every formula; [[08_FEIS_Engineering_Intelligence_Systems/03_Digital_Construction_Knowledge_Library/FEIS-DCKL-0005 - AI Instruction and Skill Reference\|trap cases]] every calculator must pass | Each worked step names its formula number. TRAP-01 to TRAP-05 are covered by tests |
| | Use the real inside diameter, and check friction with a second method | DN40 is 40.9 mm inside. The steps show a second friction formula and how far apart the two are |
| | Slow water lets dirt settle, fast water brings noise and wear | Warnings on the first screen and in the report, whatever limit was typed |
| | A full tank is heavy | "This water weighs about 1.0 tonnes. The structural engineer must know." |
| | [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-006_ENGINEERING_CALCULATION_ENGINE_MODULE_STANDARD\|Keep the reasoning with the result]] | Touch any number to see formula, numbers, source and "checked by an engineer: no" |
| **CORE** (reasoning) | [[10_FDG_CORE_Intelligence/FDG_CORE_REASONING_ACCEPTANCE_CASES_2026-09-30\|Cases]] R01, R04 to R07, R09, R10, R13, R14 | 36.46 hp and not 15.78; zero is not empty; one fault never hides another; nothing fits is said; exactly on the limit counts as within |
| **FAIS** (audit) | [[22_FDG_Audit_Intelligence_System/04_Engineering_Audit/FAIS_ENGINEERING_CRITICAL_FINDINGS_2026-09-30\|Faults found in an older FDG tool]] | Became rules R3 to R7 of the plan, each with tests |
| | [[22_FDG_Audit_Intelligence_System/10_System_and_Software_Audit/FAIS-SSA-1001 - Evidence-First Software Defect Diagnosis and Minimal Repair Protocol\|Find the cause before the repair]] | Each fault was reproduced by a failing test before it was fixed |
| **FPIS** (platform design) | [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/03_FDG_Premium_Experience_Design_and_Implementation_Mandate\|The building is the main picture, three to six labels, no decoration, never let a drawing look like verified engineering]] | Three labels, no glow or particles, "Sample data" on the picture, "drawn larger than life" under it |
| **FSIS** (security) | [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack\|S07, S08 and S14 to S17 apply]]. The rest does not: no server, accounts, payments or uploads | The page may only load its own files. Typed names are only ever text. Updates are checked by checksum. The test key is made for each run and thrown away |
| **FLIS** (legal) | [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard\|Red lines]] and the [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate\|release gate]] | Never "safe" or "approved". No code tables, brands or catalogues. The release gate is still ahead: this is a test version for the founder |
| **FMCIS** (collaborators) | [[21_FDG_Multi_Collaborator_Intelligence_System/01_Architecture/FMCIS-DISP-001 - Delegation First Agent Execution Rule\|Fewest tokens at the same quality]], independent review by risk | Built directly by one agent that already had the context. No second AI provider has reviewed it yet |

**Looked at, nothing needed:** FBIS (no selling), FBPOIS and FWAIS (no work orders), FSvIS, FEXIS and the Hub.

## What this app gives back

Proposals, not yet approved by the owners of these systems.

1. **For FPJIS:** the checker in `tests/manifest.test.mjs` can be copied to any project that keeps an `fpjis-manifest.yaml`. It also refuses "passed" when the evidence file is missing or does not say so. That rule came from a real mistake here: the record said passed before the phone tests had run. The FPJIS contract is an approved document, so nothing was added to it: that needs the founder's word.
2. **For FEIS:** test the *words* of a formula, not only the result. The test puts the values into the printed formula and calculates it again.
3. **For FPIS:** three faults that no normal test showed. A warning existed in the engine but on no screen. The controls covered the field on a phone that reports no touch screen. A label was squeezed when the phone's letters were wider. Test with other letters, another pointer, and look at real pictures.
4. **For every test suite:** break the code on purpose, one line at a time, and see whether a test notices. That found seven gaps here. And never wait a fixed time or swipe a fixed number of times: look for the thing itself, with a limit.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_Computational_Engineering_Simulation_and_Validation/FEIS-CESV-0001 - Live Building Systems Simulator Build Plan|FEIS-CESV-0001]] → [[Projects/Active/FEIS-Live-Simulator/README|this app]] → this document
