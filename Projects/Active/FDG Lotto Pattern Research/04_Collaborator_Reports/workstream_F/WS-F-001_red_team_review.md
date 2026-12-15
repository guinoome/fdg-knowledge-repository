---
document_type: Collaborator report (README section 8.3 template)
workstream: F - Independent red-team review
status: REPRODUCED (harness), findings dispositioned in PREREG-v1 deviation D2
---

# WS-F-001: Independent red-team review of the edge-validation harness

    engagement_id: FDG-LOTTO-UL658-001-F
    collaborator: independent reviewer agent (fresh context, did not write the code)
    provider_model: Claude (Anthropic), same provider as the builder; Codex/second-provider review unavailable on this workstation
    workstream: F
    game_spec_version: GAME-SPEC-UL658-v1
    dataset_version: UL658-DS1-946da82ef6ef (sha256 946da82e...7eb6)
    cutoff_date: 2026-12-15 (last draw in dataset)
    method: adversarial code and statistics review; independent re-implementation of key checks
    hypotheses_pre_registered: yes, 00_Governance/PREREGISTRATION_v1.md (commit d4d19bd)
    assumptions: reviewer worked on a copy; holdout not yet scored at review time
    tests_and_parameters: see "Checked and correct" below; scripts in review_scripts/
    holdout_protocol: review completed before the holdout was opened
    results: 0 blockers, 2 major, 10 minor findings (below)
    random_baseline: reviewer's own size simulation, 200 fair histories x 7 variants outside the calibration set
    limitations: single provider (builder and reviewer are both Claude models); no human statistician yet
    candidate_combinations: none
    reproduction_steps: python review_scripts/<script>.py <path to project> [args]; e.g. size_sim.py <proj> 200 1000 out.json
    reviewer: this report is the review; to be countersigned by a human or second-provider reviewer
    status: REPRODUCED
    next_action: human or second-provider review of the final report and the holdout result

## Findings and disposition

| # | Severity | Finding | Disposition |
|---|---|---|---|
| 1 | MAJOR | M1 z compares the gain with the method's own (negative) null mean, so a forecast worse than uniform could be declared an edge (dev example: hot:w=100,beta=0.3, z = +2.12 with gain -202.6 nats) | **Fixed before holdout (D2.1):** edge rule now also requires beating uniform (M1 gain > 0). Render text corrected. Test `test_confirmatory_rule_requires_beating_uniform` |
| 2 | MAJOR | Power reported for one test at 0.05, not for the actual rule (Holm 0.05/22, dev z > 0, both halves z > 0) | **Fixed (D2.2):** power reported under the full rule as well. Hot learner reaches 80% only at delta 0.5; oracle at 0.3 |
| 3 | MINOR | Leakage test checked only the first target per variant; a strategy that cheats after its first call would pass | **Fixed (D2.4):** every target, state carried, off-by-one negative control, Logistic refit boundary. Reviewer's stronger test found 0 failures in 46 variants (no actual leak) |
| 4 | MINOR | Docstring claimed the null is exact for any method; a score-reactive method inflates size (17.1% vs 5%) | **Fixed (D2.5):** docstring corrected; no registered method reacts to its own score |
| 5 | MINOR | Method-of-moments heterogeneity bound too tight (0.63%) because A01 sits at the null's 5.8th percentile | **Fixed (D2.3):** simulation inversion, about 1.1% |
| 6 | MINOR | Selection by raw M1 total favours near-uniform forecasts (bayes:w=all chosen over bayes:w=200) | **Not changed on purpose:** pre-registered; changing it after seeing development results would be a forking path. Reported as a limitation |
| 7 | MINOR | A17 measures drift against 6/58, not the number's own mean, so it partly re-tests frequency (corr. 0.54 with A01) | **Exploratory bridge CUSUM added (D2.3)**; A17 kept as registered |
| 8 | MINOR | Audit is upper-tail only, cannot flag "too regular" draws (A01, A09, A17, A18 lower tails 0.03-0.06) | **Exploratory lower-tail and two-sided p added (D2.3)**; none survives Holm |
| 9 | MINOR | Ledger: tail deletion undetected, self-reported timestamps, late predictions scored, naive timestamp crash, invalid result accepted | **Fixed (D2.4):** external head check, late excluded, results validated, naive flagged, one write per draw. Timing evidence = git push before the draw |
| 10 | MINOR | Digests only in memory; holdout could be re-run; dev code hash not checked | **Fixed (D2.4):** manifest + predictions written before scoring; holdout refuses a second run; dev predictions must regenerate bit-for-bit (verified for all 46) |
| 11 | MINOR | Calibration covers 6 methods x 100 histories only | **Supplemented:** reviewer's size check on 7 further variants, 200 histories: 4.8% of p < 0.05, 0.96% < 0.01, 0.08% < 0.0023 (2,600 p-values); see `review_scripts/size_sim_output.txt` |
| 12 | MINOR | Oracle used proportional weights, not true inclusion probabilities | **Fixed (D2.2)** |

## Checked and found correct (reviewer's independent checks)

- Combinatorics: C(58,6), match distribution, 36/58, its variance, sum distribution by an independent method, odd/low/adjacent/decade/digit distributions by 1M-draw Monte Carlo; adjacency formula against brute force on 6-of-20.
- Data: independent parse of the raw table, 1,578 rows, 0 invalid; 2 exact duplicates confirmed; 3 reordered rows placed correctly; 0 mismatches across all 1,576 rows (date, published order, jackpot, winners, raw index, sorted combination). Published order is not sorted.
- Seeding does not depend on the target's result.
- Analytic null moments equal full enumeration on a small game; M1 null expectation = -sum KL <= 0; half-period z recomputed exactly; `score()` catches altered probabilities, tickets and indices; Monte Carlo p formula correct and tie-conservative.
- `select_variants` and `confirmatory` produce exactly the 22 registered tests; Holm and BH match a reference on 2,000 random inputs.
- 13 of 19 audit statistics recomputed independently on the real data: exact match.
- Fast power forecasters equal the real strategy objects (max difference 1e-17); planted-bias model correct.
- Economics matches closed form and brute force; break-even jackpot PHP 1.17B at 2M tickets gives EV = 25.00.
- Ledger chain, alteration and middle-deletion detection, 13:00 UTC cutoff.

**Reviewer's verdict (verbatim in substance):** a NO-EDGE result can be trusted to mean "no edge large enough to be detected": no look-ahead, correctly sized. The detectable effect must be stated under the real decision rule. An M1 edge must also show a positive gain (now enforced).
