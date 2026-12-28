---
title: FEIS Live Simulator, start receipt (P0)
status: DRAFTED
owner: FEIS
created: 2026-12-28
project: FEIS-SIM-001
record_label: "TOP-TIER ALTERNATE: Opus 5.6"
---

# Start receipt (P0)

The [[03_Agentic Framework/FDG_PROJECT_START_SKILLS_SECURITY_GATE_2026-10-25|project-start gate]] asks for this page before the first line of code. **It is late.** On 2026-12-28 the tools for screen design and phone testing were checked at 07:50, before the first code at 08:02. The list of the five tools was made at 09:28, and this page was written in the evening, after the build.

**Founder's approval, 2026-12-28:** "yes, start building the water screen", with the download of three.js. Nothing was installed on the computer, merged into `main` or published.

## The five tools of the gate

| Tool | Class | What was done |
|---|---|---|
| Claude Code Setup | VERIFIED_EQUIVALENT | Its skill is present but was not run. The set-up was read by hand instead: one plugin declared by the repository, one hook on the computer (RTK, shorter command output), 78 project skills. Nothing was missing for this work |
| Superpowers 6.1.1 | VERIFIED_INSTALLED | Used: written plan, test first, find the cause before the repair, proof before "done" |
| Claude Security | VERIFIED_EQUIVALENT | Not installed. The points of [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack\|FSIS-0803]] that apply (S07, S08, S14 to S17) have their own tests in the app. No independent reviewer |
| Caveman | NOT_APPLICABLE | Present, not used: it shortens text, and evidence must stay complete |
| OmniRoute | NOT_APPLICABLE | One AI provider. Nothing went through a gateway |

## The other tools

| Tool | Status |
|---|---|
| UI UX Pro Max 2.11.0 | `UX_P0_VERIFIED`, used |
| Taste skill | `INSTALLED_SOURCE_VERIFIED` in this checkout only, used, not committed |
| ARTEMIS (real phone testing) | `BLOCKED_WITH_EVIDENCE`: not set up, and no test phone. Android emulators on GitHub were used instead |
| Review by a second AI provider | Not possible: the `codex` command is not on this computer |
| Free Claude Code gateway | Not installed, not needed |

**Computer:** Windows 11, Claude Code 2.1.220 on the command line and the desktop app, model Claude Opus 5.6, Node 24.16.0, Python 3.14.5, Git 2.55.0, Java 21.0.10, Android build tools 35.0.0.

**Proof that this set-up writes working code:** the [[Projects/Active/FEIS-Live-Simulator/docs/TEST_REPORT|test report]].

**Way back:** the app lives in one folder and one workflow file on its own branch. Deleting the branch removes it.

## Receipt in the form of FMCIS-P0-HARNESS-001

```yaml
task_id: FEIS-SIM-001
source_commit_main: 99656ddc
project_branch_and_handover: claude/feis-live-simulator, Projects/Active/FEIS-Live-Simulator/README.md
user_outcome: Move a slider on a cut-open building and see at once how water, pump and pipe change.
context:
  semantic_refs: [FEIS-CESV-0001 at 99656ddc, FEIS HVAC and MEP Library at 11432dee]
  episodic_refs: [docs/TEST_REPORT.md]
  procedural_refs: [FDG-P0-SKILLS, FMCIS-P0-HARNESS-001, FPJIS-CORE-3517, FSIS-0803, FPIS-UX-0007]
  changed_this_turn: [water screen, Android app, tests, project record]
  blocking_unknowns: [founder's phone test, licensed engineer's check]
dispatch:
  status: NOT_REQUIRED
  worker_receipt: NOT_EXECUTED
execution:
  status: VERIFIED_FOR_SCOPE
  actual_tests: [docs/TEST_REPORT.md]
  stop_reason: the approved water screen is built; the next steps need people
evaluation:
  deterministic: docs/TEST_REPORT.md
  independent: NOT_RUN
  human_acceptance: PENDING
knowledge_return:
  status: BRANCH_ONLY for the code, VERIFIED_MAIN for the status in FEIS-CESV-0001
  sha_and_path: af99f148, FEIS-CESV-0001 on main
repeat_check:
  reasked_known_user_details: 0
  source_for_answer: FEIS-CESV-0001
```

**Next allowed step:** the founder tries the app on a real phone. Corrections from that test may be built. The air, cooling and building screens each wait for the founder's go.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[Projects/Projects_Master_Index|Projects Master Index]] → [[Projects/Active/FEIS-Live-Simulator/README|FEIS Live Simulator]] → this receipt
