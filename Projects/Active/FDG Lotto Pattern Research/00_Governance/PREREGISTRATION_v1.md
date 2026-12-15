---
project: FDG Lotto Pattern Research
document_type: Pre-registration (hypotheses, tests, splits, decision rule)
version: PREREG-v1
status: Frozen before any analysis of the draw history
created: 2026-12-16
game: PCSO Ultra Lotto 6/58
dataset_version: UL658-DS1-946da82ef6ef
dataset_sha256: 946da82ef6ef0a58d2dabbce25fe26030118e0cf78a688f1e3f6bc67e7497eb6
code_sha256_at_registration: d44abfabd6fe5efd4b4c8a5c547dee19179d9579fcc31db0e4265ba7081ea4e9
---

# Pre-registration PREREG-v1: does any method beat random selection in Ultra Lotto 6/58?

This document fixes, **before any test is run on the real draw history**, what will be tested, how, on which draws, and what result would count as evidence of a predictive edge. It is committed and pushed to GitHub before the analyses run; the commit timestamp is the evidence. Any later change is a deviation and is listed in section 9, never edited in place.

## 1. Question and hypotheses

**Question.** Does any candidate-generation method, using only draws published before a target draw, select numbers that match that draw better than random selection does?

**H0 (fair draw).** Each Ultra Lotto 6/58 draw is an independent, uniformly random sample of 6 distinct numbers from 1-58, in random order.

Under H0 every ticket, however it was chosen, has exactly the same match distribution (hypergeometric: 0.6207 expected matches; 1 in 40,475,358 for six). So "beats random" is equivalent to "H0 is false in a way the method exploits". Two families of tests follow.

## 2. Data

- Source: PCSO official archive, Search Lotto Draw Result by Date, captured 2026-12-15T16:51:57Z (raw table SHA-256 `20c9762f...`). The archive starts in 2016; earlier draws are out of scope.
- Dataset UL658-DS1: 1,576 valid draws, 2016-01-03 to 2026-12-15, after dropping 2 exact duplicate rows and placing 3 out-of-order rows by draw date (all logged in `01_Data/DATA_QUALITY_REPORT.md`).
- Index t = 0..1575 in draw-date order.

## 3. Family A: randomness audit (all 1,576 draws)

Nineteen statistics, each with a Monte Carlo p-value from **5,000** datasets of 1,576 draws simulated under H0 (seed 20261216). Upper tail; ties counted as extreme; p = (1 + #null >= observed) / (B + 1).

| ID | Statistic |
|---|---|
| A01 | Number frequencies, sum (count - n*6/58)^2 / (n*6/58) |
| A02 | Frequency homogeneity across 4 equal chronological blocks (contingency chi-square) |
| A03 | Pair co-occurrence dispersion over all 1,653 pairs |
| A04 | Largest pair count |
| A05 | Triple co-occurrence dispersion over all 30,856 triples |
| A06 | Largest triple count |
| A07 | Sum of six numbers vs its exact distribution (bins with >= 10 expected) |
| A08 | Odd count per draw vs hypergeometric |
| A09 | Low (1-29) count per draw vs hypergeometric |
| A10 | Adjacent-number pairs per draw vs exact distribution |
| A11 | Decade-group totals |
| A12 | Ending-digit totals |
| A13 | Lag-1 overlap with previous draw, abs(z) of the mean |
| A14 | Overlap portmanteau, lags 1-10, sum of z^2 |
| A15 | Pooled gaps between appearances vs geometric(6/58) |
| A16 | Per-number runs test, sum of z^2 |
| A17 | Largest standardised CUSUM of any number (change point) |
| A18 | Published ball position x number uniformity (assumes published order = draw order) |
| A19 | Pairs of draws sharing 5 or more numbers |

Correction: Holm family-wise at alpha = 0.05 over all 19. Benjamini-Hochberg q reported alongside. Effect size: z against the simulated null; heterogeneity bound tau (spread of true per-number probabilities) with a one-sided 95% upper bound.

**Interpretation rule.** A Holm-significant result is a reason to investigate (data error, rule or machine change, publication-order artefact) before any claim; it is not by itself a usable edge.

## 4. Family B: walk-forward backtests

### 4.1 Periods (by index, fixed now)

| Period | Target indices | Draw dates | Role |
|---|---|---|---|
| Burn-in | 0-199 | 2016-01-03 to 2017-09-08 | History only, never a target |
| Development | 200-999 (800 draws) | 2017-09-10 to 2023-03-28 | Exploratory; selects one variant per family |
| Holdout | 1000-1575 (576 draws) | 2023-03-31 to 2026-12-15 | Confirmatory; opened once, after the development selection is written |

For every target t, a method sees only draws 0..t-1 (enforced in code: a read-only copy of those rows; tested by altering future draws and checking that no prediction changes). All predictions of a period are generated and hashed before any is scored.

### 4.2 Methods (14 families, 46 variants, fixed in `lotto_lab/strategies.py`)

| Family | Hypothesis tested | Variants |
|---|---|---|
| uniform | Baseline / negative control | 1 |
| hot | Frequent numbers keep coming (window 10/20/50/100/200/all; beta 0.1/0.3) | 12 |
| cold | Rare numbers are "due" | 12 |
| recency | Exponentially recent frequency (half-life 10/30/100; beta 0.1/0.3) | 6 |
| overdue | Long current gap means due (gambler's fallacy) | 2 |
| short_gap | Recently drawn numbers repeat | 2 |
| markov | Previous draw's numbers predict the next (a = 10/50) | 2 |
| bayes | Empirical-Bayes shrinkage of frequencies (all / last 200) | 2 |
| logistic | L2 logistic regression on frequency, gap and last-draw features, refit every 100 draws | 1 |
| ensemble | Fixed average of hot(all,0.1), recency(30,0.1), markov(50), bayes(all), logistic | 1 |
| pair | Tickets built from over-represented pairs (all / last 200) | 2 |
| triple | Tickets seeded from most frequent triples | 1 |
| balanced | 3 odd, 3 low, central sum, no 3-run, <= 2 per decade | 1 |
| coverage | Wheel of disjoint tickets | 1 |

Each method produces **K = 10 tickets per draw** (marginal forecasters: ticket 1 = six highest-probability numbers, tickets 2-10 sampled in proportion to the forecast). Seeds derive from master seed 20261216, method key and draw date.

### 4.3 Metrics

- **M1, forecast skill** (marginal forecasters only): total log-score gain in nats over the period versus the uniform forecast, using the Bernoulli log score of each number's inclusion probability. Proper scoring rule: under H0 its expectation is <= 0 for any forecast.
- **M2, operational**: total main-number matches over the 10 tickets per draw.
- Secondary (reported, not decisive): tickets with >= 3, >= 4, >= 5, 6 matches; conviction-ticket matches; each holdout half separately.

### 4.4 Null distributions

Hold the method's frozen predictions fixed and redraw every target uniformly at random, **B = 10,000** times (common random numbers across methods). One-sided upper-tail Monte Carlo p-value. The exact conditional mean and variance (normal approximation) are reported alongside.

### 4.5 Selection rule (development -> holdout)

Per family, the variant with the highest development M1 total (marginal forecasters) or highest development M2 z (ticket constructors) goes to the holdout. Applied by code (`select_variants`), not by hand. Single-variant families pass automatically.

### 4.6 Confirmatory family and decision rule

Confirmatory tests: for each of the 13 non-uniform families' selected variant, M1 (9 marginal families) and M2 (all 13), so **22 tests**. Holm family-wise correction at alpha = 0.05. The uniform method's M2 is a negative control outside the family.

A method is reported as **EDGE_SUPPORTED_FOR_REVIEW** only if all three hold:
1. Holm-adjusted holdout p < 0.05 for that metric;
2. development z > 0 for the same metric;
3. holdout z > 0 in both the first and second half of the holdout.

Otherwise the verdict for that method is NOT_DEMONSTRATED. If no test qualifies, the study verdict is **NO_PREDICTIVE_EDGE_DEMONSTRATED**. Even an EDGE_SUPPORTED result is not a usable edge until independently reproduced and confirmed prospectively (section 6), and checked against economics (section 7).

## 5. Harness validation (run before interpreting results)

- **Size:** 100 simulated fair histories of 1,576 draws, six methods scored on targets 1000-1575 with B = 1,000; the rate of p < 0.05 must be near 5% and p-values near uniform. Audit battery on 500 fresh fair histories; family-wise Holm rejection rate must be at most about 5%.
- **Power:** planted-bias lotteries (6 numbers with weight 1 + delta, delta = 0.05, 0.10, 0.15, 0.20, 0.30, 0.50; 200 simulations each); detection rate of the audit (A01) and of hot / Bayes learners and an oracle that knows the bias. This defines the minimum detectable effect that a null result actually rules out.

## 6. Prospective test

From the frozen dataset, each family's selected variant writes 5 candidate tickets for the next draw (2026-12-18) into the hash-chained ledger `05_Draw_Records/predictions/ledger.jsonl` before the draw time (21:00 Asia/Manila). After official results are published, scores are appended; entries are never edited. A prospective evaluation with the M2 metric is pre-registered for after 300 scored draws (about two years).

## 7. Economics

Expected value per PHP 25 ticket by jackpot size and tickets sold (unknown, sensitivity 0.5M-8M), with 20% tax above PHP 10,000 and pari-mutuel sharing, plus break-even jackpot. Exploratory only: whether jackpot-hit draws contain more numbers 1-31 (a prize-sharing, not a winning-probability, question).

## 8. Disclosure of prior exposure to the data

During acquisition the analyst saw, without computing any statistic: raw rows 1-400 (2016-01-03 to 2018-12-23), about 50 rows around the flagged dates in 2019, 2021 and 2022 (development period), and the last two rows (2026-12-13 and 2026-12-15, holdout). The method grid in section 4.2 was written from the project README and standard lottery folklore, not from these rows.

## 9. Deviations

None at registration. Any change after this commit (a code fix, a parameter, a period) is appended here with date, reason and effect, and the original result is kept.

**D1 (2026-12-16, implementation only).** The first development backtest run stopped with an out-of-memory error before producing any result: building the B = 10,000 null for 800 targets needed a 3.5 GB intermediate array. `nullsim.random_subset_indices` now generates large requests in consecutive blocks from the same seeded generator (tests `test_blocked_subset_generation_valid_and_deterministic` and `test_small_requests_unchanged_by_blocking`). No method, parameter, period, metric or decision rule changed. The null replicates are a different (equally valid, still seed-fixed) sample than an unblocked run would have drawn; the audit null (1,576 x 58 keys per dataset) is a single block and is unaffected. Code SHA-256 after the fix: `69e1b896ae44a20edc4c123ff1b828318b0f44f50344f036d48e7440cb2e81d7`.

**D2 (2026-12-16, after the independent red-team review, before the holdout was opened).** The development results, the audit, calibration and power had been run and committed (2718dcf); the holdout had not been scored. Changes:

1. *Decision rule, stricter (review finding 1).* The M1 z-test compares a method's log-score gain with that method's own null mean, which is always negative, so a forecast that is worse than uniform could still pass. A fourth condition is added to section 4.6: the method must actually beat the uniform baseline in the holdout (M1 gain > 0 nats; M2 matches above the fair expectation, already implied by z > 0). This can only remove edges, never add one.
2. *Power reported under the actual rule (finding 2).* Section 5 power was a single test at 0.05; the rule needs Holm's first threshold 0.05/22, development z > 0, both holdout halves z > 0 and condition 4. The power analysis now reports both (the audit's A01 at Holm's first threshold 0.05/19); the history, tickets and single-test columns use the same random streams as the original run. The oracle uses the true inclusion probabilities rather than proportional weights (finding 12).
3. *Exploratory audit additions (findings 5, 7, 8), outside the registered family.* Lower-tail and two-sided p-values ("too regular?"), a Brownian-bridge CUSUM (A17 measures drift against the fixed rate 6/58), and a simulation-based bound on the spread of per-number probabilities replacing the method-of-moments bound, which collapses when A01 is below its null mean. The 19 registered statistics, their null and their p-values are unchanged.
4. *Process controls (findings 3, 9, 10).* The leakage test now alters the future at every target and regenerates the whole sequence (plus a deliberately leaky negative control and a Logistic refit-boundary case); prediction digests and the holdout predictions are written to disk before scoring; the holdout refuses to run twice; when the code hash differs from the development run, the selected methods' development predictions must regenerate with identical digests or the holdout stops. Ledger: late predictions are excluded from scoring, official results are validated, naive timestamps are flagged, truncation is detectable against an externally recorded head hash (commit message), and a draw's predictions can be written only once.
5. *Documentation (finding 4).* The claim that the outcome-randomisation null is exact for any method is corrected: it holds for fixed-rule methods (all 46 registered ones), not for methods that react to their own running score.

Not changed, deliberately: the selection rule (finding 6: raw M1 total favours near-uniform forecasts, e.g. bayes:w=all over bayes:w=200). Changing it after seeing the development results would be a forking path; it is reported as a limitation. Calibration coverage (finding 11) is supplemented by the reviewer's independent size check on 7 further variants (4.8% below 0.05, 2,600 p-values), recorded in `04_Collaborator_Reports/`.

Check: all 46 development prediction sets regenerated under the D2 code have digests identical to the committed development run. 144 tests pass. Code SHA-256 after D2: `f7c6fe7364ea20abd0b8c1abbf3d50aa0878eb0f3aac0d302ba30ea71d9fbcca`. Audit and power were re-run under this code; calibration was not re-run (scoring code unchanged).
