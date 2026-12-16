---
document_type: Collaborator report (README section 8.3 template)
workstream: A-E (data, descriptive statistics, probability, hypothesis tests, predictive modelling)
status: PROPOSED
---

# WS-AE-001: Builder report for Ultra Lotto 6/58 edge validation

    engagement_id: FDG-LOTTO-UL658-001-AE
    collaborator: Claude Code (builder session)
    provider_model: Claude Opus 5.5 (claude-opus-5-5)
    workstream: A-E
    game_spec_version: GAME-SPEC-UL658-v1 (00_Governance/GAME_SPEC_UL658.md, config/ul658.json)
    dataset_version: UL658-DS1-946da82ef6ef, sha256 946da82ef6ef0a58d2dabbce25fe26030118e0cf78a688f1e3f6bc67e7497eb6
    cutoff_date: 2026-12-15 (last draw in the dataset; also the data cutoff of the prospective ledger)
    method: lotto_lab harness, code sha256 f7c6fe7364ea20abd0b8c1abbf3d50aa0878eb0f3aac0d302ba30ea71d9fbcca
            (registered d44abfab...; deviations D1, D2 in PREREGISTRATION_v1.md section 9)
    hypotheses_pre_registered: yes, 00_Governance/PREREGISTRATION_v1.md, committed d4d19bd before any statistic was computed
    assumptions:
      - each draw is 6 distinct numbers from 1-58; published order = draw order (A18 only)
      - current prize rules (PHP 25 ticket, PHP 100 for 3 matches, shared pools for 4 and 5) apply; history unverified
      - other players pick at random (economics); tickets sold per draw unknown, 0.5M-8M sensitivity
    tests_and_parameters:
      - randomness audit A01-A19, Monte Carlo null B = 5,000, Holm over 19 (BH reported)
      - walk-forward backtest, 14 families / 46 variants, K = 10 tickets per draw, outcome-randomisation null B = 10,000
      - periods: burn-in draws 1-200; development 800 draws (2017-09-10..2023-03-28); holdout 576 draws (2023-03-31..2026-12-15)
      - calibration: 100 fair histories x 6 methods (B = 1,000); 500 fair histories for the audit
      - power: planted bias delta 0.05-0.50, 200 simulations each, single-test and full-rule detection
    holdout_protocol: one variant per family selected on development by a pre-registered rule; 22 confirmatory tests;
      edge = Holm p < 0.05 and dev z > 0 and both holdout halves z > 0 and beats uniform; holdout opened once (run guard)
    results:
      - data: 1,578 raw rows, 1,576 accepted, 0 rejected; 2 duplicates dropped, 3 reordered, 1 jackpot anomaly flagged
      - audit: 0 of 19 rejected; lowest p 0.0654 (A05)
      - development: 8 of 87 tests p < 0.05 (exploratory, uncorrected), best p 0.0010
      - holdout: NO_PREDICTIVE_EDGE_DEMONSTRATED; all 22 Holm p = 1.000; smallest raw p 0.0605 with gain below uniform
      - power under the rule: 80% detection at delta 0.3 (audit, oracle) and delta 0.5 (learners)
      - diffuse-bias bound: spread <= 1.1% of 6/58 (95% one-sided); best possible ticket at that bound about 1 in 36.0M
      - economics at PHP 730.9M jackpot: EV PHP 14.53-20.60 per PHP 25 ticket
    random_baseline: uniform:default in every comparison (holdout M2 3,566 matches vs 3,575.2 expected, z -0.17),
      plus the outcome-randomisation null for every method
    limitations: see 06_Decisions/FINAL_REPORT_UL658_EDGE_VALIDATION.md section 7 (single provider; one data source;
      no pre-2016 data; moderate bias ruled out, small bias not; finite method space; selection rule favours near-uniform)
    candidate_combinations: 70 tickets for the 2026-12-18 draw (14 methods x 5) in 05_Draw_Records/predictions/ledger.jsonl,
      ledger head bf7b211296ed6f658b85def066555ce80d0564011bdbeb863e2e3f44dd15d1c1 (14 entries), pushed in d362d68.
      EXPLORATORY research records, unscored; every ticket has jackpot odds 1 in 40,475,358
    reproduction_steps: see final report section 9; `python -m pytest -q` (144 pass), `python -m lotto_lab verify
      --expected-n 14 --expected-head bf7b2112...`, `python 03_Backtesting/verify_dev_reproduction.py`
    reviewer: WS-F-001 (independent Claude reviewer, fresh context; same provider). Human or second-provider review pending
    status: PROPOSED
    next_action: countersignature by a human statistician or Codex; score the 2026-12-18 draw with
      `python -m lotto_lab score --target 2026-12-18 --numbers <official result>`; second-source cross-check of the dataset
