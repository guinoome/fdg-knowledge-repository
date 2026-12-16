---
project: FDG Lotto Pattern Research
document_type: Collaborator handover and research protocol
status: Proposed
owner: Founder / FDG project owner
coordinator: Nex / FMCIS
created: 2026-12-16
version: 1.0
canonical: true
---

# FDG Lotto Pattern Research
## Collaborative research handover, statistical methodology and validation protocol

**Objective:** Build a reproducible multi-collaborator research process that studies historical lottery draws, tests for measurable signals, and generates clearly labelled candidate combinations for a specified future draw.

**Critical limitation:** No collaborator, model, algorithm, pattern, or historical dataset can guarantee the next winning combination in a properly operated independent random lottery. If all valid outcomes are equally likely, historical frequencies, overdue numbers, hot/cold labels, and visual patterns do not change the probability of the next draw. This project must never claim otherwise.

This is a research and decision-support exercise, not a guaranteed winning system. Participation and ticket spending must remain within a fixed entertainment budget. Never borrow, chase losses, or increase spending because a model reports confidence.

---

## 1. Executive direction

We will investigate the problem through independent analytical workstreams rather than ask every collaborator to produce numbers using the same method.

Objectives:

1. Establish the exact lottery game rules and obtain a complete, verified draw-history dataset.
2. Test whether historical outcomes are consistent with the stated random mechanism.
3. Develop independent candidate-generation methods and compare them with simple random baselines.
4. Measure performance using chronological backtesting, not retrospective pattern fitting.
5. Consolidate findings into a transparent research ledger and, only if requested, produce candidate combinations with no claim of certainty.

**More collaborators increase the breadth of hypotheses and the chance of finding data or implementation errors. They do not increase the mathematical probability that a chosen ticket wins.** More collaborators can also create more false discoveries unless testing is controlled.

## 2. First gate: define the game precisely

Do not begin number analysis until the following game specification is confirmed.

| Required field | Meaning |
|---|---|
| Lottery operator and jurisdiction | Official operator and country |
| Game name | Exact game being analysed |
| Draw format | Choose 5 from 1–N, or a five-digit ordered result |
| Number range | Minimum and maximum valid number |
| Draw size | How many main numbers are drawn |
| Order | Whether order matters |
| Repetition | Whether duplicate digits/numbers are allowed |
| Bonus number | Whether a separate bonus number exists |
| Draw schedule | Official dates and draw identifiers |
| Rule-change history | Changes to range, draw size, machine, or procedure |
| Target draw | Specific draw date and rules |
| Official data source | Operator archive or official downloadable data |

“Five-digit combination” is ambiguous. It may mean an ordered five-digit code where leading zeroes matter; five distinct numbers selected from a larger range where order does not matter; or five numbers selected with replacement where duplicates are allowed. These formats have different sample spaces. Never mix them in one dataset or model.

### 2.1 Basic probability reference

For an ordered five-digit result with each digit 0–9 and independent uniform digits:
- Possible results: 10^5 = 100,000.
- Probability of one exact sequence: 1 / 100,000.

For five distinct numbers selected without order from 1 through N:
- Possible combinations: C(N,5) = N! / (5!(N-5)!).
- Probability of one exact combination: 1 / C(N,5).

For five distinct numbers where order matters:
- Possible ordered results: N! / (N-5)!.
- Probability of one exact ordered result: 1 / [N!/(N-5)!].

These are examples, not assumptions about the target game. Calculate actual probabilities only after the rules are confirmed. Prize tiers, bonus balls, and split-prize rules require separate calculations.

## 3. Statistical foundation and non-negotiable rules

### 3.1 Independent draws

If a draw is fair and independent, the probability of a valid outcome on the next draw is not increased because it:
- has not appeared for a long time;
- appeared frequently in the past;
- appeared in the previous draw;
- forms a visually attractive pattern;
- has a high or low sum;
- is odd/even balanced;
- is selected by several AI models.

The gambler's fallacy is the belief that a number becomes “due” because it has not appeared recently. Assuming a recent streak must continue is another form of pattern overinterpretation.

### 3.2 Randomness can look patterned

Random sequences naturally contain clusters, gaps, streaks, uneven short-window frequencies, repeated numbers across adjacent draws, and apparent pair/triple relationships. Finding a pattern after looking at the data is not evidence that it predicts future outcomes. A pattern must be specified before testing and evaluated on unseen future draws.

### 3.3 No certainty language

Prohibited claims:
- guaranteed winning combination;
- AI has cracked the lottery;
- overdue numbers are due to appear;
- a combination has a higher chance without a valid mechanism and independently verified evidence;
- model accuracy claims without a precise metric, denominator, baseline, time window, and untouched test set.

Use “candidate combination”, “exploratory signal”, “hypothesis”, or “no predictive advantage demonstrated”.

## 4. Research architecture: independent collaborator workstreams

Assign collaborators distinct work packages. Each collaborator must use the same frozen dataset version but an independent analytical method. Do not let one collaborator's candidate numbers influence another collaborator's initial analysis.

### Workstream A — Data acquisition and provenance

**Mission:** Build the authoritative draw-history dataset.

Tasks:
1. Identify official operator result sources and rule documents.
2. Collect every available draw, preserving original published values and draw identifiers.
3. Record source URL, retrieval date, publication date, game rules, and corrections.
4. Check missing draw dates, duplicate draw IDs, invalid numbers, impossible combinations, and rule changes.
5. Compare records directly against official results.
6. Publish a versioned CSV plus a data dictionary.

Deliverables:
- draw_history.csv
- data_dictionary.md
- source_register.md
- data_quality_report.md
- dataset version and SHA-256 checksum

Do not silently correct a source record. Preserve raw values and log normalized values and reasons.

### Workstream B — Descriptive statistics and frequency analysis

**Mission:** Describe the data without claiming that description equals prediction.

Analyses:
- overall frequency per number/digit;
- rolling frequency windows (20, 50, 100, and all available draws);
- inter-arrival gaps and gap distributions;
- consecutive-draw overlap;
- odd/even distribution;
- low/high distribution, with split defined in advance;
- sum and range distributions;
- consecutive runs;
- ending-digit distribution where relevant;
- pair and triple co-occurrence counts.

Deliver charts and tables, uncertainty intervals where appropriate, comparison with theoretical expectations, and an explicit note that historical deviation alone is not predictive evidence.

### Workstream C — Probability and combinatorics

**Mission:** Calculate the exact sample space and theoretical probabilities.

Tasks:
- enumerate valid outcome space from confirmed game rules;
- calculate exact jackpot and secondary-tier probabilities;
- distinguish ordered from unordered outcomes;
- calculate expected number frequency and variance under the null model;
- calculate expected pair/triple frequencies;
- quantify ticket overlap and portfolio coverage;
- identify duplicate or invalid candidate tickets.

Use exact combinatorics where feasible. Validate formulas independently with a second implementation or hand calculation.

### Workstream D — Statistical hypothesis testing

**Mission:** Test whether observed outcomes depart from the specified random model.

Candidate tests, selected only when appropriate:
- chi-square goodness-of-fit for number/digit frequencies, checking expected-count assumptions;
- runs tests for sequence structure;
- serial-dependence tests for lag relationships;
- permutation or Monte Carlo tests for statistics without a safe analytic null approximation;
- pair/triple co-occurrence tests against the correct combinatorial null;
- change-point analysis only where a plausible operational change exists.

Controls:
- pre-register hypotheses and test statistics before inspecting the holdout period;
- account for multiple comparisons (for example, Holm correction or false-discovery-rate control);
- report effect size and uncertainty, not just p-values;
- distinguish statistical significance from practical predictive value;
- investigate rule changes, machine changes, data errors, or procedural changes before inferring a mechanism.

A small p-value is not proof of an exploitable pattern. It can result from chance, data errors, unmodelled rule changes, or repeated testing.

### Workstream E — Predictive modelling and candidate generation

**Mission:** Test whether any model performs better than random selection on future, unseen draws.

Compare:
1. Uniform random baseline.
2. Frequency-weighted sampling (exploratory only).
3. Recency-weighted frequency (exploratory only).
4. Gap-based or “overdue” selection (test the gambler's-fallacy hypothesis).
5. Pair/co-occurrence scoring.
6. Constraint-based generation (sum, parity, range, spread).
7. Simple probabilistic or Bayesian shrinkage models.
8. Machine-learning models only if dataset size, signal hypothesis, and validation design justify complexity.

Do not presume a complex model is better. A model that memorizes historical draws is a failed model.

Every method must output its name/version, input dataset version and cutoff, features and assumptions, exact generation procedure and random seed, candidate combinations, calibrated probabilities only if genuinely calibrated, reproducible code or pseudocode, and evaluation results on the same holdout protocol.

### Workstream F — Independent red-team review

**Mission:** Challenge the research rather than generate another competing set of numbers.

Review questions:
- Is the lottery format correctly specified?
- Is the dataset complete and traceable?
- Is there look-ahead leakage?
- Were hypotheses selected after seeing results?
- Were enough models and parameter settings tested to create multiple-testing risk?
- Are baselines fair?
- Are metrics aligned with the actual prize objective?
- Does improvement survive a chronological holdout?
- Can another collaborator reproduce the result?
- Is the claimed advantage economically meaningful after ticket cost and prize sharing?

Try to falsify any claimed edge. Resolve disagreements with evidence, not model consensus.

## 5. Data schema and integrity controls

Recommended canonical CSV columns:

| Column | Type | Description |
|---|---|---|
| game_id | string | Stable game identifier |
| draw_id | string | Official draw number |
| draw_date | ISO date | Official draw date |
| rule_version | string | Rules effective for this draw |
| number_1...number_k | integer/string | Main result in official representation |
| bonus_number | integer/string/null | Separate bonus result |
| source_url | string | Official result source |
| retrieved_at | ISO datetime | Retrieval timestamp |
| verified | boolean | Independently checked |
| notes | string | Corrections, anomalies, caveats |

Preserve leading zeroes for digit-based games by storing the complete result as a string. Do not coerce a five-digit result such as 00317 into integer 317.

Validation checks:
- one row per official draw ID;
- no duplicate draw IDs;
- date and draw schedule consistency;
- all values inside applicable rule range;
- correct count of drawn values;
- duplicate values rejected only if rules prohibit them;
- sorted/unsorted representation handled consistently;
- rule version attached to every draw;
- all records traceable to a source.

Raw source data must be immutable. Derived datasets and cleaned tables must be reproducible from the raw source.

## 6. Backtesting protocol — the most important test

Do not evaluate a method by how well it explains old draws after the fact. Use chronological walk-forward evaluation.

### 6.1 Procedure

For each historical target draw:
1. Give the model only draws that occurred before the target date.
2. Generate the same number of candidate tickets that the operational strategy would generate.
3. Freeze and timestamp candidates before revealing the target result.
4. Compare candidates with the actual result.
5. Record matches and relevant prize-tier outcomes.
6. Advance to the next draw and repeat.

Use an initial training period, a validation period for model/parameter selection, and a final untouched chronological test period. Use rolling-origin evaluation if enough draws exist.

Do not shuffle time-series rows into a random train/test split. Never allow future draws, future-derived statistics, or revised records unavailable at the time to leak into model inputs.

### 6.2 Metrics

Report:
- exact jackpot matches;
- number of main-number matches per ticket;
- bonus-number matches, separately;
- prize-tier hits using official rules;
- average matches per ticket;
- distribution of match counts;
- cost per ticket and total test spend;
- gross prize, net result, and prize-sharing assumptions where verifiable;
- performance versus uniform random tickets generated under identical conditions;
- confidence intervals or Monte Carlo uncertainty;
- number of draws and tickets evaluated.

For a fair lottery, expected match distribution is determined by the game's combinatorics. Compare each method to that baseline. Do not declare success because a method performs well on a few draws.

### 6.3 Stop/go decision

A method is not accepted merely because it has a positive historical score.

A candidate signal may advance only if it was specified before the final holdout was opened; data and code are reproducible; it beats the correct random baseline on a meaningful pre-defined metric; the result is not explained by multiple testing or leakage; the effect is stable across time windows and rule-consistent periods; and independent review reproduces the finding.

Even then, this is evidence of a historical predictive association, not a guarantee. Investigate apparent edges for operational causes and independent confirmation.

## 7. Combination generation and ticket-set design

The generator may create candidate sets using uniform random sampling, reproducible seeded sampling, validity constraints, diversity controls to reduce overlap between tickets, and optional descriptive filters for research comparison.

**A filter that removes combinations with unusual-looking patterns does not increase the probability of an individual remaining combination in a fair draw.** It only changes which combinations are selected.

For multiple tickets:
- report exact ticket count;
- report duplicates and overlap;
- measure valid outcome-space coverage;
- distinguish increased coverage from improved prediction;
- do not imply a diversified set is more likely per ticket than any other valid ticket.

Reducing the chance of sharing a jackpot is a different objective from increasing the chance of winning. It requires evidence about other players' selection behaviour and does not change the draw probability of the selected combination. Do not infer player behaviour without data.

## 8. Collaborator independence and coordination

Nex/FMCIS coordinates assignments and consolidates evidence. The lead analyst must not dictate candidate numbers to independent workstreams before their first submissions.

### 8.1 Independent first pass

Each collaborator receives the same game specification, frozen dataset version, research questions and reporting template, plus a bounded workstream and submission cutoff. Each submits findings independently before seeing other collaborators' candidate outputs.

### 8.2 Cross-review

After independent submissions:
1. Exchange methods and evidence, not just final number sets.
2. Ask a different collaborator to reproduce calculations.
3. Red-team the strongest apparent signal.
4. Record accepted, rejected, and unresolved findings.
5. Consolidate candidate sets only after validation.
6. Preserve minority findings where supported by evidence.

Agreement among AI models is not an independent statistical test if they share data, assumptions, prompts, or training biases.

### 8.3 Required collaborator report

Every collaborator must use this template:

    engagement_id: <unique reference>
    collaborator: <person or agent>
    provider_model: <model/version if known>
    workstream: <A-F>
    game_spec_version: <version>
    dataset_version: <version and checksum>
    cutoff_date: <latest draw allowed in analysis>
    method: <method name and version>
    hypotheses_pre_registered: <yes/no + reference>
    assumptions: <list>
    tests_and_parameters: <list>
    holdout_protocol: <description>
    results: <measured results>
    random_baseline: <measured baseline>
    limitations: <list>
    candidate_combinations: <optional; label exploratory>
    reproduction_steps: <commands/code>
    reviewer: <independent reviewer>
    status: <PROPOSED | REPRODUCED | REJECTED | BLOCKED>
    next_action: <specific action>

No candidate list is accepted without method, data cutoff, and evaluation record.

## 9. Shared project ledger

Maintain one central ledger containing:
- game specification and rule versions;
- raw data source register;
- dataset version and checksum;
- data-quality issues;
- pre-registered hypotheses;
- collaborator assignments;
- model/method registry;
- backtest runs and random seeds;
- candidate combinations by draw cutoff;
- actual draw outcomes;
- performance metrics;
- independent review findings;
- final disposition and next action.

Never overwrite old predictions after a draw. Store a timestamped, immutable prediction record so performance can be audited honestly.

Suggested project structure:

    FDG-Lotto-Pattern-Research/
    ├── README.md
    ├── 00_Governance/
    ├── 01_Data/raw/
    ├── 01_Data/processed/
    ├── 02_Research/descriptive_statistics/
    ├── 02_Research/probability_models/
    ├── 02_Research/hypothesis_tests/
    ├── 02_Research/candidate_generation/
    ├── 03_Backtesting/preregistration/
    ├── 03_Backtesting/runs/
    ├── 04_Collaborator_Reports/workstream_A_to_F/
    ├── 05_Draw_Records/predictions/
    ├── 05_Draw_Records/actual_results/
    ├── 06_Decisions/accepted_rejected_unresolved/
    └── 07_Handover/CURRENT_HANDOVER.md

This is a proposed project structure, not a claim that these directories or automation already exist.

## 10. Recommended technical implementation

Start small and reproducible:
- Python for data validation, statistical analysis, simulation, and backtesting;
- CSV/Parquet for versioned datasets;
- notebooks only when exploratory work materially improves reviewability;
- plain Python scripts for repeatable calculations;
- Git for version history and collaborator review;
- Markdown for decisions, assumptions, and handovers.

Minimum code modules:
- validate_draw_data.py
- calculate_probabilities.py
- descriptive_analysis.py
- hypothesis_tests.py
- generate_candidates.py
- walk_forward_backtest.py
- compare_to_random.py
- export_report.py

Requirements:
- deterministic runs where possible;
- explicit random seeds;
- no hidden external API dependency for core calculations;
- game rules stored in one validated configuration;
- unit tests for probability formulas, valid-combination generation, data integrity, and backtest cutoff enforcement;
- clear error handling for missing, duplicated, or malformed draws.

Follow FDG's open-source-first preflight: SEARCH → VERIFY → COMPARE → DECIDE → PROTOTYPE → TEST → AUTHORIZE → INTEGRATE → DOCUMENT. Review licensing, maintenance, security, privacy, portability, and actual fit.

## 11. Risks and controls

| Risk | Control |
|---|---|
| Gambler's fallacy | Explain independence and compare with theoretical baseline |
| Overfitting | Chronological holdout and walk-forward testing |
| Multiple comparisons | Pre-registration and multiplicity correction |
| Data errors | Official sources, immutable raw data, validation and checksum |
| Look-ahead leakage | Enforce date cutoffs in code and tests |
| Model agreement bias | Independent first pass and red-team review |
| False confidence | No unsupported probabilities or certainty language |
| Excessive ticket spending | Fixed entertainment budget; no chasing losses |
| Rule changes | Version rules and segment the dataset |
| Unverifiable claims | Require reproducible code, results and source references |

## 12. Acceptance criteria

- [ ] Exact game and draw rules are confirmed.
- [ ] Official data sources are documented.
- [ ] Raw history is preserved and versioned.
- [ ] Data-quality checks pass or exceptions are documented.
- [ ] Theoretical probabilities are independently checked.
- [ ] At least one descriptive analysis is reproducible.
- [ ] A uniform random baseline is implemented.
- [ ] Candidate methods use chronological backtesting.
- [ ] No look-ahead leakage is present.
- [ ] Multiple-testing and overfitting risks are addressed.
- [ ] An independent reviewer reproduces key results.
- [ ] Every candidate is timestamped before its target draw.
- [ ] Final report distinguishes facts, calculations, assumptions, and unknowns.

Passing these criteria validates the research process. It does not validate a guaranteed winning strategy.

## 13. Immediate execution sequence

**Phase 0 — Clarify the game**
- Confirm exact lottery game, operator, jurisdiction, number range, draw size, ordering, repetition rules, and target draw.
- Do not begin model comparison until complete.

**Phase 1 — Establish data**
- Workstream A collects and validates official history.
- Freeze dataset v1 and publish its checksum.
- Workstream C independently confirms sample space and theoretical probabilities.

**Phase 2 — Parallel independent analysis**
- B describes the history.
- D tests pre-registered hypotheses.
- E builds baseline and candidate generators.
- F reviews assumptions and test design.

**Phase 3 — Reproduce and backtest**
- Run every candidate using the same chronological evaluation protocol.
- Compare with random selection using equal ticket counts.
- Reject methods that fail to demonstrate repeatable out-of-sample improvement.

**Phase 4 — Consolidate**
- Nex/FMCIS compiles findings and unresolved issues.
- An independent reviewer verifies the final report.
- Founder decides whether to continue, pause, or close the research.

## 14. Current status and first action

**Status:** Proposed. No lottery game has yet been confirmed in this handover. No draw dataset has been acquired or validated. No predictive advantage has been demonstrated. No winning combination is being claimed.

**First required input from the project owner:** Identify the exact game to analyse. Specify whether this is a five-digit ordered game or a five-number draw such as 5/___, and identify the official operator.

Once confirmed, the first executable deliverable is the **Game Specification + Official Source Register + Dataset Inventory**, not a speculative list of winning numbers.

### Status update: 2026-12-16 (appended; the text above is kept as the original handover)

**Game confirmed by the founder:** PCSO Ultra Lotto 6/58. Full specification in [`00_Governance/GAME_SPEC_UL658.md`](00_Governance/GAME_SPEC_UL658.md).

**Result: NO_PREDICTIVE_EDGE_DEMONSTRATED.** Status PROPOSED, awaiting countersignature by a human statistician or a second provider.

- **Data.** 1,576 official draws (2016-01-03 to 2026-12-15), dataset `UL658-DS1-946da82ef6ef`, 0 rejected rows. Issues are documented in [`01_Data/DATA_QUALITY_REPORT.md`](01_Data/DATA_QUALITY_REPORT.md).
- **Randomness audit.** 0 of 19 pre-registered tests reject a fair draw after correction.
- **Confirmatory holdout.** Fourteen methods (one per family, chosen on 800 earlier draws) were tested once on 576 unseen draws. None beat random selection; every Holm-adjusted p is 1.000.
- **Ruled out.** A 30% bias on a few numbers would have been detected by the randomness audit about 96% of the time, though the learning methods would have noticed it only about 60% of the time. A diffuse bias is bounded at about 1.1%, which would move the best possible ticket only from 1 in 40.5M to about 1 in 36M.
- **Economics.** At the current jackpot, a PHP 25 ticket returns PHP 14.53 to 20.60 in expectation.
- **Prospective test.** Candidates for 2026-12-18 are in the hash-chained ledger [`05_Draw_Records/predictions/ledger.jsonl`](05_Draw_Records/predictions/ledger.jsonl). They are research records with equal odds (1 in 40,475,358), not picks.

Read [`06_Decisions/FINAL_REPORT_UL658_EDGE_VALIDATION.md`](06_Decisions/FINAL_REPORT_UL658_EDGE_VALIDATION.md) (10 sections). The next actions and the §12 acceptance status are in [`07_Handover/CURRENT_HANDOVER.md`](07_Handover/CURRENT_HANDOVER.md). The protocol and its deviations are in [`00_Governance/PREREGISTRATION_v1.md`](00_Governance/PREREGISTRATION_v1.md).

Still no winning combination is claimed, and none can be: the evidence says this game offers no predictive edge to find.

## 15. Methodological references

Use authoritative, accessible sources and record exact versions consulted:
- Official lottery operator rules, draw archives, and published procedures.
- Standard probability and combinatorics references for finite sample spaces and sampling without replacement.
- Statistical references for goodness-of-fit, runs tests, permutation testing, multiple comparisons, and confidence intervals.
- Reproducible forecasting references for rolling-origin / walk-forward evaluation and leakage prevention.

Do not cite social-media “prediction systems”, numerology, or unverified claims as statistical evidence. Such ideas may be recorded as hypotheses only if converted into testable, pre-registered methods.

**FDG research principle:** Evidence can improve our understanding of a random process. It cannot manufacture predictive information that the process does not contain.
