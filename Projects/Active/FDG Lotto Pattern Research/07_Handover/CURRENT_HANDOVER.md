---
document_type: Current handover
project: FDG Lotto Pattern Research
updated: 2026-12-16
branch: claude/fdg-lotto-pattern-validation-c69f9b
status: Ultra Lotto 6/58 study complete, result PROPOSED (awaiting countersignature)
---

# Current handover: FDG Lotto Pattern Research

## Where things stand

- **Question.** Does any number-selection method beat random selection on PCSO Ultra Lotto 6/58?
- **Answer.** **NO_PREDICTIVE_EDGE_DEMONSTRATED** on a pre-registered, one-shot confirmatory holdout of 576 draws. The randomness audit found 0 of 19 rejections.
- **Read first:** [Final report](../06_Decisions/FINAL_REPORT_UL658_EDGE_VALIDATION.md).
- **Protocol:** [Pre-registration v1](../00_Governance/PREREGISTRATION_v1.md), including deviations D1 and D2 in §9.

Do not re-run the holdout, and do not edit any file under `03_Backtesting/runs/` or `05_Draw_Records/predictions/ledger.jsonl`. The holdout command refuses a second run; the ledger is append-only and hash-chained.

## Open actions, in priority order

| # | Action | Who | How |
|---|---|---|---|
| 1 | Score the 2026-12-18 prospective ledger once PCSO publishes the result | any collaborator | `python -m lotto_lab score --target 2026-12-18 --numbers <published order>`, then `verify --expected-n 14 --expected-head bf7b2112…d1c1` *before* scoring, commit, push |
| 2 | Countersign or reject the final report | human statistician, or Codex when installed | Re-run section 9 of the report; check the scripts in `04_Collaborator_Reports/workstream_F/review_scripts/` |
| 3 | Cross-check the dataset against an independent second source | Workstream A | Source S3 in `01_Data/SOURCE_REGISTER.md`; record mismatches, do not edit the canonical file in place |
| 4 | Decide whether to keep the prospective ledger running to the pre-registered 300 scored draws | founder | Optional. It costs only data entry, and it cannot detect small biases either |

## P0 harness receipt (FMCIS-P0-HARNESS-001)

| Field | Value |
|---|---|
| Source commit and handover | `main` at 6963d63, the project README (collaborator handover), read before starting |
| Reused decisions | README §3 non-negotiable rules, the §6 backtesting protocol, the §6.3 stop/go criteria, the §8.3 report template, the §9 folder layout; the founder's master research prompt (2026-12-16) for game, analyses, models and report sections |
| Delta this session | Game spec, source register, dataset UL658-DS1, data dictionary and quality report, `lotto_lab` harness with 144 tests, pre-registration, development backtest, randomness audit, calibration, power, economics, red-team review, D1 and D2, confirmatory holdout, prospective ledger, final report, this handover |
| Unresolved source | Pre-2016 draws (not served by the archive); a second independent source; historical prize rules and ticket prices; tickets sold per draw; 4-match share values |
| Dispatch | Two real subagent runs (Claude, separate contexts): the red-team reviewer (WS-F-001, scripts in `workstream_F/review_scripts/`) and a read-only fact-check of the final report, whose findings were applied before commit. No Codex or second provider (`where codex` finds nothing): **single-provider review** |
| Tests | 144 automated tests pass; the 46 development digests reproduce under the final code; the ledger verifies (14 entries, head `bf7b2112…`). Outputs are in [`evidence/SESSION_EVIDENCE_2026-12-16.md`](evidence/SESSION_EVIDENCE_2026-12-16.md) |
| Reviewer outcome | 0 blockers, 2 major and 10 minor findings, all dispositioned before the holdout (D2) |
| Avoidable question repeated | No. The founder was not asked anything; the game came from the master prompt |
| Knowledge-return commit | The commit that adds this file; see `git log -- "Projects/Active/FDG Lotto Pattern Research/07_Handover/CURRENT_HANDOVER.md"` |
| Harness status | Not claimed as HARNESS VERIFIED. The controlled resume and negative tests of FMCIS-P0-HARNESS-001 were not run in this session |

**Project-start skills (FDG-P0-SKILLS).** Superpowers, the Claude Code setup advisor and `security-review` appear in this session's available skills, but none was formally invoked. This is an offline statistical analysis with no UI, accounts, network service, credentials or customer data, so NO_UI_SCOPE applies and FSIS-0805 is not applicable. The files in the final commit were scanned for secrets and personal data before it was made; the command and its result are in the evidence file. Caveman and OmniRoute were not used.

## README §12 acceptance criteria

| Criterion | Status | Evidence |
|---|---|---|
| Exact game and draw rules confirmed | Done; historical rules unverified | `00_Governance/GAME_SPEC_UL658.md`, `config/ul658.json` |
| Official data sources documented | Done | `01_Data/SOURCE_REGISTER.md` |
| Raw history preserved and versioned | Done | `01_Data/raw/` (hashes in `DATASET_VERSION.json`) |
| Data-quality checks pass or exceptions documented | Done | `01_Data/DATA_QUALITY_REPORT.md` |
| Theoretical probabilities independently checked | Done (reviewer) | WS-F-001, `check_comb.py` |
| A descriptive analysis is reproducible | Done | `02_Research/descriptive_statistics/` |
| Uniform random baseline implemented | Done | `uniform:default`, outcome-randomisation null |
| Candidate methods use chronological backtesting | Done | `lotto_lab/backtest.py`, `03_Backtesting/` |
| No look-ahead leakage | Done | Full-sequence leak test over 46 variants plus a negative control; reviewer's own test |
| Multiple-testing and overfitting risks addressed | Done | Holm/BH, one-shot holdout, development-only selection |
| An independent reviewer reproduces key results | Partly: same provider | WS-F-001; human or second-provider review pending |
| Every candidate timestamped before its target draw | Done | Ledger written 2026-12-15 18:19 UTC; commit d362d68 at 2026-12-15 18:19:49 UTC, confirmed on the remote (evidence file) before the 2026-12-18 cutoff |
| Final report separates facts, calculations, assumptions and unknowns | Done | Labels [Fact], [Calc], [Assumption], [Unknown] |

## Working notes for the next collaborator

- **Windows, this workstation.** Controlled Folder Access blocks Python from writing inside the vault. Generate files in a scratch copy, then land them with git: `hash-object -w`, `update-index --cacheinfo`, `checkout --`.
- **Data capture.** The PCSO archive returns 403 to scripts. Capture it in a browser and record hashes (`01_Data/SOURCE_REGISTER.md`).
- **Test setup.** `pytest.ini` restricts collection to `tests/`. The reviewer scripts take a project path as an argument and are not tests.
