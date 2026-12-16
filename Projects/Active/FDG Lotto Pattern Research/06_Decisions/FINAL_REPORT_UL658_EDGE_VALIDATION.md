---
document_type: Final research report
project: FDG Lotto Pattern Research
game: PCSO Ultra Lotto 6/58 (GAME-SPEC-UL658-v1)
dataset_version: UL658-DS1-946da82ef6ef
protocol: 00_Governance/PREREGISTRATION_v1.md (registered d4d19bd; deviations D1, D2)
verdict: NO_PREDICTIVE_EDGE_DEMONSTRATED
report_date: 2026-12-16
status: PROPOSED (awaiting human or second-provider countersignature)
---

# Ultra Lotto 6/58: does any number-selection method beat random selection?

**Short answer: no.** Fourteen methods, chosen fairly on 800 earlier draws and then tested once on 576 later draws they had never seen, did no better than random tickets. The draw history is consistent with a fair draw on all 19 pre-registered tests. A random-ticket baseline, the methods, the tests and the decision rule were all fixed and committed before the test data was opened.

Every combination of six numbers has the same chance of winning the jackpot: **1 in 40,475,358**. Nothing in this report changes that, and no part of it is a recommendation to buy tickets.

Labels used: **[Fact]** recorded data; **[Calc]** computed from data or rules; **[Assumption]** stated assumption; **[Unknown]** not established.

---

## 1. Executive findings

1. **No method beat random selection on unseen draws.** [Calc] In the confirmatory holdout (576 draws, 2023-03-31 to 2026-12-15, 10 tickets per draw per method), none of the 22 pre-registered tests came close. After Holm correction every p-value is 1.000. The smallest raw p-value was 0.0605 (cold numbers, forecast score), and that method's forecast was still worse than the uniform forecast (gain −9.68 nats). Under pure chance about one of 22 tests would fall below 0.05; none did.
2. **The best development results did not repeat.** [Calc] Methods that looked good on the development draws fell back to chance or below on the holdout. The pair-frequency method went from z = +2.05 to −2.04, the hot-number forecaster from +2.13 to −1.54, and the coverage design from +1.70 to −1.19. This is what fitting noise looks like.
3. **The draw history looks like a fair draw.** [Calc] On all 1,576 draws (2016-01-03 to 2026-12-15), 0 of 19 randomness tests reject fairness after correction; the lowest p-value is 0.065. Number frequencies, pairs, triples, sums, odd/even, low/high, consecutive numbers, decades, ending digits, repeats, gaps, runs and drift are all within chance.
4. **What the test can and cannot rule out.** [Calc] If six numbers were drawn 30% more often than the rest, the randomness audit would have caught it 96% of the time under the decision rule, but the learning methods would have noticed only about 57% to 63% of the time. They need about a 50% bias. A diffuse bias, with every number slightly off, is bounded at about **1.1% of the fair probability** (95% one-sided). Even someone who knew that bias exactly could raise their best ticket's jackpot odds only to about 1 in 36.0 million, and nobody can know it.
5. **The ticket economics are negative at the current jackpot.** [Calc, Assumptions in §4.3] At the PHP 730.9M jackpot of 2026-12-15, the expected return on a PHP 25 ticket is PHP 14.53 to 20.60, depending on tickets sold (0.5M to 8M; unknown). Break-even would need a jackpot of about PHP 0.95B to 1.31B, under assumptions that favour the player.
6. **Decision.** Close the edge search for Ultra Lotto 6/58 as **NO_PREDICTIVE_EDGE_DEMONSTRATED** (§8). The evidence gives no reason to spend further research or ticket money on frequency, recency, gap, pair, pattern or model-based number selection for this game.

---

## 2. Data quality

| Item | Value |
|---|---|
| Source | PCSO official draw archive, `https://www.pcso.gov.ph/SearchLottoResult.aspx` (S1); game rules from the PCSO Ultra Lotto 6/58 page (S2) |
| Capture | 2026-12-15 16:51 UTC, browser session; the archive refuses scripted downloads (HTTP 403) |
| Dataset | `UL658-DS1-946da82ef6ef`, SHA-256 `946da82e…7eb6`; raw table SHA-256 `20c9762f…57b0` |
| Coverage | 1,576 draws, 2016-01-03 to 2026-12-15. [Unknown] Earlier draws: the archive does not serve them |
| Raw rows | 1,578; accepted 1,576; rejected (errors) **0** |

Issues found and how they were handled [Fact]. Nothing was silently corrected.

- **2 exact duplicate rows** (2019-10-25, 2021-10-29): the later copy was dropped.
- **3 rows out of chronological order** (2021-09-10, 2021-12-10, 2022-01-09): placed by draw date.
- **1 jackpot decrease with no winner** (2017-10-13 to 2017-10-15, PHP 50.0M to 49.5M): recorded, not corrected. It may reflect a prize-rule change.
- **15 periods of scheduled draw days with no result.** The longest is 55 scheduled draws (2020-03-31 to 2020-08-04); the other 14 are 1 or 2 draws each, on dates that fall in Holy Week or between Christmas and New Year. The archive records no reason for any gap, including the 55-draw one; none was invented.
- **Draw schedule, inferred from weekdays:** Fri/Sun until 2017-02-12, then Tue/Fri/Sun.

Independent checks:
- The red-team reviewer re-parsed the raw table independently and found 0 mismatches across all 1,576 rows (date, published order, jackpot, winners, sorted combination).
- [Unknown] No second independent source has been compared yet. A candidate source is listed in `01_Data/SOURCE_REGISTER.md` as S3.

Assumptions:
- [Assumption] The archive's published number order is the order the balls were drawn. Only test A18 uses it.
- [Unknown] Historical ticket prices and prize rules are unverified. Current rules (PHP 25 ticket, PHP 100 for 3 matches, shared pools for 4 and 5 matches) come from the game page captured 2026-12-16.

Details: `01_Data/DATA_QUALITY_REPORT.md`, `01_Data/DATA_DICTIONARY.md`, `01_Data/SOURCE_REGISTER.md`.

---

## 3. Statistical analysis

### 3.1 Descriptive statistics (all 1,576 draws) [Calc]

**Number frequencies**
- Expected appearances per number: 163.0 (binomial SD 12.1).
- Most frequent: 14 (187), then 2, 34, 22, 19.
- Least frequent: 27 (137), then 23, 24, 48, 31.
- This spread is *smaller* than a fair lottery usually produces (test A01, below).

**Recent windows** of 10, 20, 50, 100 and 200 draws each produce a different "hot" and "cold" list. With 1.0 to 20.7 expected appearances per number, these lists are dominated by chance. Each was turned into a forecasting method and tested (§5) rather than trusted.

**Pairs and triples**
- The most frequent pair (2-51 and 45-52, 28 times each) is what chance predicts for the largest of 1,653 pairs: the simulated null mean is 28.6.
- The most frequent triple (1-12-19, 7 times) is also typical: null mean 7.3.

**Structure of each draw**
- Sum of the six numbers: mean 176.2 (fair 177.0), SD 40.5 (fair 39.2).
- Odd/even split, low/high split, consecutive numbers and repeats from the previous draw all match their exact distributions.
- Mean repeats from the previous draw: 0.618 (fair 0.621).

Full tables are in `02_Research/descriptive_statistics/DESCRIPTIVE_STATISTICS.md`.

### 3.2 Randomness audit: 19 pre-registered tests [Calc]

**Method**
- Null hypothesis: each draw is an independent, uniformly random set of 6 from 58.
- p-values come from 5,000 datasets simulated under that null.
- Holm family-wise correction at 0.05, with Benjamini-Hochberg q also reported.

**Result: 0 of 19 rejected.** Lowest p-values:

| Test | p |
|---|---|
| A05, triple dispersion | 0.065 |
| A11, decade groups | 0.217 |
| A16, per-number runs | 0.496 |

The other 16 lie between 0.509 and 0.973. Areas covered:
- frequency (A01) and its stability over time (A02);
- pairs and triples (A03 to A06);
- sum, odd/even, low/high, consecutive numbers, decades and ending digits (A07 to A12);
- serial dependence: repeats, lag 1 to 10, gaps, runs (A13 to A16);
- change point (A17), ball position (A18), and near-identical draws (A19).

**Exploratory checks added after review (D2)**

These are outside the registered family:
- **Lower-tail p-values** ask whether the draws were *too even*:
  - A01 0.055, A09 0.027, A17 0.030, A18 0.034.
  - The two-sided Holm minimum is 1.000, so none is significant.
  - If anything, the draws were slightly *more* even than chance. That is the opposite of an exploitable bias.
- **Brownian-bridge CUSUM** for drift: p = 0.988.

Full table: `02_Research/hypothesis_tests/RANDOMNESS_AUDIT.md`.

### 3.3 How large a bias could be hiding? [Calc]

- **Diffuse bias.** A simulation-based 95% upper bound limits the spread of the true per-number probabilities to **1.1% of 6/58** (absolute 0.00109). This bound supersedes the registered method-of-moments bound of 0.6%, which is too tight here.
- **What that bias would be worth.** At that bound, an oracle that knew every number's bias and bought the single most likely ticket would win the jackpot with probability **×1.12** that of any other ticket: about 1 in 36.0 million instead of 1 in 40.5 million. The script is `02_Research/probability_models/oracle_at_bound.py`, with output alongside it.
- **Concentrated bias.** See the power analysis, §5.4.

---

## 4. Mathematical findings

### 4.1 Exact odds per ticket [Calc]

| Matches | Probability | 1 in |
|---|---|---|
| 6 (jackpot) | 2.471 × 10⁻⁸ | 40,475,358 |
| 5 | 7.708 × 10⁻⁶ | 129,729 |
| 4 | 4.914 × 10⁻⁴ | 2,035 |
| 3 | 1.092 × 10⁻² | 91.6 |
| 3 or more | 1.142 × 10⁻² | 87.6 |

Expected matches per ticket: 36/58 = 0.6207. C(58,6) = 40,475,358.

### 4.2 Structural facts [Calc]

- Under a fair draw, every combination has the same probability. "Balanced", "spread-out" or "never-drawn-before" tickets have exactly the same odds as 1-2-3-4-5-6.
- Ticket design cannot change the expected number of matches per ticket. It only changes how matches are spread across tickets, for example disjoint tickets that cover more numbers.
- A ticket's chance of winning does not depend on past draws, because draws are independent under the null.

### 4.3 Economics [Calc, Assumptions]

**Assumptions**
- PHP 25 ticket.
- 20% tax on prize shares above PHP 10,000.
- Shared pools for 4 and 5 matches, and the jackpot shared among winners.
- The number of other winners follows a Poisson distribution, with other players picking at random.
- [Unknown] Tickets sold per draw; the sensitivity range is 0.5M to 8M.

**Expected return per PHP 25 ticket at the 2026-12-15 jackpot of PHP 730,941,675**

| Tickets sold | 0.5M | 1M | 2M | 4M | 8M |
|---|---|---|---|---|---|
| Expected return (PHP) | 20.60 | 17.96 | 16.49 | 15.50 | 14.53 |
| Jackpot needed to break even (PHP) | 0.955B | 1.091B | 1.172B | 1.236B | 1.315B |

[Assumption] If real players cluster on popular numbers, as the exploratory result in §4.4 suggests, expected shared-prize values are lower and the figures above are optimistic. Full tables are in `02_Research/probability_models/ECONOMICS.md`.

### 4.4 Prize sharing, exploratory [Calc]

- Draws that produced a jackpot winner (46 of 1,576) contained on average **4.28 numbers from 1 to 31**, against 3.22 across all draws (fair 3.21).
- The 9 draws with several winners contained 5.00 on average.
- One-sided permutation p < 0.001. The test is not part of the corrected family.
- Interpretation: players crowd "birthday" numbers. A ticket built mostly from 32 to 58 would split a jackpot less often *if* it won. This changes the payout, never the probability of winning.

---

## 5. Predictive experiments

### 5.1 Design (pre-registered before any result was seen)

**Methods.** 14 families and 46 variants, all using only draws before each target:
- uniform random (the baseline);
- hot and cold frequency, with windows of 10, 20, 50, 100, 200 and all draws;
- recency-weighted frequency;
- overdue and short-gap numbers;
- Markov transition;
- empirical-Bayes (beta-binomial) shrinkage of frequencies;
- L2-regularised logistic regression per number (the one machine-learning model);
- an ensemble;
- pair-frequency and triple-frequency tickets;
- constraint-based "balanced" tickets;
- coverage designs.

Deeper machine learning was not run. The reasoning: the audit found no dependence for a model to learn; the power analysis shows that even the right model needs a large bias; and a flexible model on about 1,000 draws mainly adds ways to overfit. A future pre-registered extension could add one.

**Metrics**
- **M1, forecast skill:** log-score gain over the uniform 6/58 forecast, for methods that output probabilities.
- **M2, ticket performance:** total matches across 10 tickets per draw.

Both are compared with 10,000 redraws of every target, with the frozen predictions held fixed.

**Periods**
- Burn-in: draws 1 to 200.
- **Development:** 800 draws, 2017-09-10 to 2023-03-28. Used only to pick one variant per family.
- **Confirmatory holdout:** 576 draws, 2023-03-31 to 2026-12-15. Opened once.

**Edge rule.** A method has an edge only if all of these hold:
1. Holm-adjusted p < 0.05 over 22 tests;
2. development z > 0;
3. z > 0 in both halves of the holdout;
4. it actually beats uniform (deviation D2).

### 5.2 Development results (exploratory) [Calc]

- Of 87 development tests (M1 for the 41 probability-forecasting variants, M2 for all 46), 8 had p < 0.05.
- The smallest p was 0.0010: hot numbers over 200 draws, 5,165 matches against 4,965.5 expected.
- With roughly 90 correlated tests and no correction, this is the expected crop of chance winners. These results were used only to select variants.

Details: `03_Backtesting/BACKTEST_DEVELOPMENT.md`.

### 5.3 Confirmatory holdout: the decisive test [Calc]

Verdict: **NO_PREDICTIVE_EDGE_DEMONSTRATED.** Every Holm-adjusted p = 1.000 and every BH q = 1.000. The verdict is the same with or without the D2 condition.

| Method (one variant per family, chosen on development) | M1 gain vs uniform (nats) | M1 z: dev → holdout | M2 matches (expected 3,575.2) | M2 z: dev → holdout |
|---|---|---|---|---|
| cold:w=all,beta=0.1 | -9.68 | +0.76 → +1.53 | 3,646 | -0.02 → +1.29 |
| hot:w=100,beta=0.1 | -29.20 | +2.13 → -1.54 | 3,584 | +0.91 → +0.16 |
| logistic:refit=100,l2=1.0 | -1.91 | +1.66 → +0.39 | 3,574 | +0.55 → -0.02 |
| balanced:default | n/a (ticket method) | n/a | 3,573 | -0.54 → -0.04 |
| uniform:default | +0.00 | +0.00 → +0.00 | 3,566 | -1.00 → -0.17 |
| triple:default | n/a (ticket method) | n/a | 3,558 | +1.16 → -0.24 |
| overdue:beta=0.1 | -18.93 | -0.60 → +0.31 | 3,561 | -1.62 → -0.25 |
| short_gap:beta=0.1 | -20.02 | +0.60 → -0.33 | 3,557 | +0.64 → -0.33 |
| ensemble:hot+recency+markov+bayes+logistic | -8.38 | -0.18 → -2.16 | 3,525 | +0.10 → -0.92 |
| bayes:w=all | +0.00 | -0.93 → +0.00 | 3,523 | -2.12 → -0.97 |
| coverage:default | n/a (ticket method) | n/a | 3,563 | +1.70 → -1.19 |
| markov:a=50 | -23.91 | -2.03 → -1.83 | 3,506 | +0.18 → -1.26 |
| pair:w=200 | n/a (ticket method) | n/a | 3,416 | +2.05 → -2.04 |
| recency:halflife=100,beta=0.1 | -32.02 | +1.11 → -2.02 | 3,447 | +0.21 → -2.31 |

**How to read the table**
- M1 gain > 0 would mean the forecast beat "6/58 for every number". Only the uniform forecast, and Bayes, which shrank to exactly uniform, reached 0. Every other gain is negative.
- z compares each method with random redraws. The z for M2 depends on how much a method's tickets overlap, so equal match counts can give different z.
- The handful of positive holdout z values (largest: cold +1.53 for M1 and +1.29 for M2) are within chance, and each fails the rule.

Details: `03_Backtesting/BACKTEST_HOLDOUT_CONFIRMATORY.md`.

**Hypothetical cost over the holdout** [Calc]

What 10 tickets per draw on every holdout draw would have cost at today's price, and what the fixed prizes would have returned:

| Method | Tickets | Cost at PHP 25 | 3 matches (PHP 100 each) | Fixed prizes won | 4 matches (pool share, value unknown) | 5 or 6 matches |
|---|---|---|---|---|---|---|
| uniform:default | 5,760 | PHP 144,000 | 70 | PHP 7,000 | 2 | 0 |
| hot:w=100,beta=0.1 | 5,760 | PHP 144,000 | 54 | PHP 5,400 | 1 | 0 |
| cold:w=all,beta=0.1 | 5,760 | PHP 144,000 | 59 | PHP 5,900 | 3 | 0 |
| recency:halflife=100,beta=0.1 | 5,760 | PHP 144,000 | 50 | PHP 5,000 | 0 | 0 |
| overdue:beta=0.1 | 5,760 | PHP 144,000 | 55 | PHP 5,500 | 2 | 0 |
| short_gap:beta=0.1 | 5,760 | PHP 144,000 | 69 | PHP 6,900 | 5 | 0 |
| markov:a=50 | 5,760 | PHP 144,000 | 57 | PHP 5,700 | 4 | 0 |
| bayes:w=all | 5,760 | PHP 144,000 | 53 | PHP 5,300 | 3 | 0 |
| logistic:refit=100,l2=1.0 | 5,760 | PHP 144,000 | 60 | PHP 6,000 | 2 | 0 |
| ensemble:hot+recency+markov+bayes+logistic | 5,760 | PHP 144,000 | 49 | PHP 4,900 | 3 | 0 |
| pair:w=200 | 5,760 | PHP 144,000 | 51 | PHP 5,100 | 2 | 0 |
| triple:default | 5,760 | PHP 144,000 | 60 | PHP 6,000 | 3 | 0 |
| balanced:default | 5,760 | PHP 144,000 | 67 | PHP 6,700 | 1 | 0 |
| coverage:default | 5,760 | PHP 144,000 | 67 | PHP 6,700 | 3 | 0 |
| *Fair expectation, any method* | 5,760 | PHP 144,000 | 62.9 | PHP 6,290 | 2.83 | 0.045 |

- [Unknown] The value of a 4-match share depends on how many other tickets matched four; the archive does not publish it.
- No method produced a 5-match or a jackpot.
- Fixed prizes return about PHP 1.09 per PHP 25 ticket on average, whatever the method.

### 5.4 Harness validation: could the test have found an edge? [Calc]

**Size, on fair simulated histories**
- Over 1,100 backtest p-values, 4.6% fell below 0.05 and 0.5% below 0.01.
- The reviewer's independent check on 7 further variants (2,600 p-values) gave 4.8% below 0.05.
- The audit's family-wise false-rejection rate was 6.2% (SE about 1.1%), slightly above the 5% target but within noise of it. Three single tests ran a little high: A03 7.2%, A07 7.0%, A08 7.8%.
- The Bayes forecast's M1 test is conservative, because the forecast is often exactly uniform.

The backtests are close to their nominal size. A slightly liberal audit would make false *rejections* more likely, so it cannot explain the audit's zero rejections.

**Power.** Six numbers were planted with extra weight δ; 200 simulations per δ. The table gives the fraction detected under the full decision rule.

| δ | Inclusion probability, favoured vs other | Audit A01 | Hot learner M1 | Bayes learner M1 | Oracle M1 | Hot learner M2 |
|---|---|---|---|---|---|---|
| 0.10 | 0.1123 vs 0.1024 | 0.040 | 0.000 | 0.005 | 0.125 | 0.000 |
| 0.20 | 0.1210 vs 0.1014 | 0.460 | 0.140 | 0.145 | 0.730 | 0.010 |
| 0.30 | 0.1292 vs 0.1005 | **0.960** | 0.565 | 0.625 | **0.980** | 0.100 |
| 0.50 | 0.1445 vs 0.0987 | 1.000 | **1.000** | **1.000** | 1.000 | 0.690 |

**Minimum detectable effect, at 80% detection under the rule**
- audit and oracle: δ = 0.3;
- hot and Bayes learners: δ = 0.5.

A bias of δ = 0.3 would itself have made a jackpot about 4.3 times as likely for a ticket of exactly the favoured numbers. That bias is the kind the audit rules out.

Details: `03_Backtesting/POWER_AND_CALIBRATION.md`.

**Process checks**
- No look-ahead: a test alters every future draw and regenerates each prediction for all 46 variants, with a deliberately leaky negative control that is caught.
- Predictions were hashed and written to disk before scoring.
- The holdout refuses a second run.
- All 46 development prediction sets regenerate bit-for-bit under the final code f7c6fe73 (`03_Backtesting/verify_dev_reproduction.py`). The holdout run re-checked the 14 selected methods before it scored anything.
- 144 automated tests pass.

---

## 6. Candidate combinations

These are research records, not picks. Each selected method wrote five tickets for the **2026-12-18** draw into the hash-chained ledger `05_Draw_Records/predictions/ledger.jsonl`.

| Field | Value |
|---|---|
| Written at | 2026-12-15 18:19 UTC, before the 2026-12-18 13:00 UTC cutoff |
| Data cutoff | draw of 2026-12-15 |
| Dataset | UL658-DS1-946da82ef6ef |
| Code | f7c6fe73… |
| Committed and pushed | d362d68 |
| Ledger head | `bf7b2112…d1c1`, 14 entries |

Validation status of every candidate: **PROSPECTIVE, UNSCORED**. Its method showed **no edge** in the confirmatory holdout. **Each ticket's jackpot probability is 1 in 40,475,358, the same as any other ticket.**

| ID | Method | Tickets (sorted) | Entry hash | Holdout verdict for this method |
|---|---|---|---|---|
| UL658-20261218-01 | uniform:default | 08-14-17-27-30-34<br>05-22-26-31-35-40<br>09-15-19-22-27-56<br>12-25-44-49-53-57<br>02-09-14-17-42-45 | `e5d9458413e7` | no edge |
| UL658-20261218-02 | hot:w=100,beta=0.1 | 14-34-43-45-54-57<br>14-22-28-34-39-43<br>08-16-19-47-50-55<br>05-07-11-20-41-46<br>06-10-11-17-19-33 | `0cd587945c7a` | no edge |
| UL658-20261218-03 | cold:w=all,beta=0.1 | 23-24-27-31-42-48<br>09-23-24-26-35-57<br>04-05-09-42-44-56<br>03-37-44-46-50-55<br>02-06-13-15-32-33 | `152b665d0202` | no edge |
| UL658-20261218-04 | recency:halflife=100,beta=0.1 | 12-14-34-43-51-57<br>01-03-11-18-20-56<br>02-06-07-12-55-58<br>04-06-17-26-37-44<br>08-19-30-31-32-56 | `6811566444a5` | no edge |
| UL658-20261218-05 | overdue:beta=0.1 | 16-19-35-43-53-58<br>02-19-20-29-45-49<br>03-21-39-43-49-55<br>08-12-32-33-36-57<br>09-11-23-37-48-54 | `85183848bde8` | no edge |
| UL658-20261218-06 | short_gap:beta=0.1 | 12-14-34-39-40-55<br>03-04-09-30-31-44<br>26-33-37-39-42-45<br>01-04-18-31-39-41<br>09-13-35-37-44-51 | `d7e78cb680a2` | no edge |
| UL658-20261218-07 | markov:a=50 | 10-11-14-19-30-45<br>09-20-31-39-50-53<br>03-10-11-12-20-25<br>05-24-25-38-42-45<br>01-09-15-21-22-44 | `d627d3fd2b7b` | no edge |
| UL658-20261218-08 | bayes:w=all | 21-28-42-46-48-58<br>09-11-23-24-46-54<br>23-34-38-46-52-56<br>01-34-35-39-45-55<br>10-33-39-43-49-56 | `469454131368` | no edge |
| UL658-20261218-09 | logistic:refit=100,l2=1.0 | 12-20-31-33-37-39<br>02-15-19-26-29-33<br>02-04-19-23-44-57<br>08-12-19-39-43-45<br>03-23-29-35-42-45 | `c62f6acd71f5` | no edge |
| UL658-20261218-10 | ensemble:hot+recency+markov+bayes+logistic | 14-29-34-45-47-51<br>29-30-31-37-46-57<br>02-15-17-21-33-39<br>04-06-23-26-42-47<br>09-20-32-41-43-53 | `62d8f79e0b73` | no edge |
| UL658-20261218-11 | pair:w=200 | 12-19-20-28-50-51<br>45-49-51-52-54-57<br>15-17-23-30-33-57<br>26-49-51-52-54-57<br>01-03-12-14-34-43 | `44105f63670e` | no edge |
| UL658-20261218-12 | triple:default | 01-09-12-19-22-43<br>07-09-19-32-51-53<br>09-14-19-20-22-43<br>02-05-11-17-34-45<br>02-09-19-22-32-51 | `f5906ef96b29` | no edge |
| UL658-20261218-13 | balanced:default | 12-13-20-33-42-49<br>07-15-16-32-54-57<br>16-22-25-33-40-43<br>07-19-22-30-40-41<br>04-11-25-36-54-57 | `21486ed0cd86` | no edge |
| UL658-20261218-14 | coverage:default | 03-09-28-44-48-49<br>02-14-22-23-45-58<br>13-30-37-42-53-57<br>07-17-19-26-27-33<br>01-05-11-20-25-32 | `bf7b211296ed` | no edge |

Scoring after the draw: `python -m lotto_lab score --target 2026-12-18 --numbers <official result>`. Scores are appended; entries are never edited.

---

## 7. Limitations

1. **Review by a single provider.** The builder and the red-team reviewer are both Claude models: separate contexts, same provider. Codex is not installed on this workstation and no human statistician has reviewed the work. Agreement between AI agents is not evidence; the conclusion rests on the pre-registered test.
2. **Data**
   - One official source.
   - No draws before 2016.
   - No second-source cross-check yet.
   - Published order assumed to be draw order (affects A18 only).
   - Historical prices and prize rules unverified.
   - Tickets sold and 4-match share values unknown.
3. **Power.** The study rules out moderate-to-large bias. Small biases cannot be excluded; §3.3 shows they would be worth very little even to someone who knew them.
4. **Method space.** 14 families and 46 variants. It does not test every conceivable method, nor information about the physical draw equipment, which is unavailable.
5. **Selection rule.** Choosing by raw development forecast score favours near-uniform forecasts; Bayes with all draws shrank to exactly uniform throughout the holdout. The rule was pre-registered and kept unchanged (review finding 6).
6. **Audit**
   - Upper-tail tests only by registration; lower tails were added as exploratory.
   - A17 measures drift against the fixed rate 6/58.
   - Audit calibration over 500 simulations: family-wise 6.2%; A03, A07 and A08 at 7.0% to 7.8%.
7. **Exposure.** During acquisition the analyst saw some raw rows without computing statistics (pre-registration §8).
8. **Deviations.** D1 (memory fix) and D2 (a stricter rule plus process controls after review) were both made before the holdout was opened and are documented in pre-registration §9. D2 can only remove edges.
9. **Timing evidence.** The timing evidence for the prospective ledger is the GitHub push before the draw, not an independent notary.

---

## 8. Recommendations

1. **Close the question for this game.** Record Ultra Lotto 6/58 as NO_PREDICTIVE_EDGE_DEMONSTRATED, pending countersignature. On this evidence, stop allocating research resources to number-selection methods of the kinds tested.
2. **Tickets**
   - No ticket spending is justified as an investment. The expected return is negative at the current jackpot under every sales assumption tested.
   - Any play is entertainment. Its budget should be set in advance by the founder and not raised because of this research.
   - Any combination, including a Lucky Pick, has the same odds.
   - The only data-based nuance is exploratory: avoiding mostly-birthday numbers may reduce sharing *if* a ticket wins.
3. **Low-cost follow-ups**
   - Score the 2026-12-18 ledger.
   - Ask a human statistician, or Codex when available, to countersign this report and the reviewer scripts.
   - Cross-check the dataset against a second source.
   - The pre-registered prospective evaluation, at 300 scored draws, is optional: it costs only data entry, and the power analysis says it cannot detect small biases either.
4. **Reopen only if:**
   - verifiable new information about the draw mechanism appears; or
   - someone proposes a specific new method with a pre-registered power analysis at its claimed effect size, tested only on draws after 2026-12-15.
5. **Reuse the harness.** The code is driven by a game configuration. The same audit and backtest can check another PCSO game, or any claim that "this method beats random", without rebuilding it.

---

## 9. Reproducibility

**Environment**
- Python 3.14, numpy 2.5.1, scipy 1.18, pytest 9.1.1 (`requirements.txt`).
- Master seed 20261216.
- Calibration (`calibration.json`) ran under the development-run code 69e1b896… The audit, power and holdout ran under f7c6fe73. D2 changed no scoring code (pre-registration §9).

**Commands** (run from the project folder):

    python -m pytest -q                                   # 144 tests
    python -m lotto_lab verify --expected-n 14 --expected-head bf7b211296ed6f658b85def066555ce80d0564011bdbeb863e2e3f44dd15d1c1
    python -m lotto_lab audit --sims 5000                 # 0 of 19, about 80 s
    python -m lotto_lab calibrate                         # then: python -m lotto_lab power
    python -m lotto_lab economics
    python -m lotto_lab backtest --phase dev --B 10000
    python 02_Research/probability_models/oracle_at_bound.py
    python 03_Backtesting/verify_dev_reproduction.py      # all 46 development digests

The holdout refuses to run a second time in the same folder; that is deliberate. To reproduce it, clone the repository fresh and run:

    python -m lotto_lab backtest --phase holdout --B 10000 --dev-run 03_Backtesting/runs/dev_946da82ef6ef_seed20261216/run.json

The digests must match `predictions_manifest.json`.

**Commit history** (branch `claude/fdg-lotto-pattern-validation-c69f9b`)

| Commit | Content |
|---|---|
| d4d19bd | Pre-registration, dataset, harness |
| 2718dcf | Development results and audit, before the holdout |
| 14e1f1d | Deviation D2, before the holdout |
| d362d68 | Holdout result and prospective ledger |

**Key hashes**

| Item | SHA-256 |
|---|---|
| Dataset | `946da82ef6ef0a58d2dabbce25fe26030118e0cf78a688f1e3f6bc67e7497eb6` |
| Code at the holdout | `f7c6fe7364ea20abd0b8c1abbf3d50aa0878eb0f3aac0d302ba30ea71d9fbcca` |
| Code at registration | `d44abfab…a4e9` |

**Evidence kept for review**
- every run file, including the frozen holdout predictions (`predictions.npz`);
- the reviewer's scripts and output (`04_Collaborator_Reports/workstream_F/`);
- all 46 development variants, including the failures.

---

## 10. Independent conclusion

The independent reviewer worked from a copy, in a fresh context, before the holdout was opened. It found:
- no look-ahead;
- correctly sized tests;
- data that reproduced exactly;
- two major problems, both fixed before the holdout (D2). One would have let a worse-than-random forecast count as an edge. The other overstated how much a null result rules out.

The reviewer's verdict was that a no-edge result from this harness can be trusted to mean "no edge large enough to detect". That verdict now applies to the result.

**Conclusion.** For PCSO Ultra Lotto 6/58, on 11 years of official results, no method tested predicts the draw better than random selection. The draw history shows no detectable departure from a fair draw. The remaining uncertainty is about biases small enough that even perfect knowledge of them would leave jackpot odds near 1 in 36 million. Within the methods tested and the effect sizes this study can detect, there is no predictive edge to find. Further spending on number-selection methods of these kinds would be chasing an edge the evidence does not show.

This conclusion awaits countersignature by a human reviewer or a second provider (status PROPOSED). It validates the research process, not any ticket.
