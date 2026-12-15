---
document_type: Game specification (README section 2 gate)
game: PCSO Ultra Lotto 6/58
version: GAME-SPEC-UL658-v1
status: Confirmed from official source on 2026-12-16
machine_readable: config/ul658.json
---

# Game specification: PCSO Ultra Lotto 6/58

| Required field | Value | Source / status |
|---|---|---|
| Operator and jurisdiction | Philippine Charity Sweepstakes Office (PCSO), Philippines | Official |
| Game name | Ultra Lotto 6/58 | Official |
| Draw format | Choose 6 from 1-58 | Official |
| Number range | 1-58 | Official; every archived draw 2016-2026 is in range |
| Draw size | 6 main numbers | Official |
| Order | Does not matter for prizes ("in any order") | Official |
| Repetition | No repeated number within a draw | Official; checked in every archived draw |
| Bonus number | None | Official |
| Draw schedule | Tuesday, Friday, Sunday, 9:00 PM Philippine time | Official (current). Archive shows Friday/Sunday only until 2017-02-12, Tuesday added from 2017-02-14 |
| Rule-change history | Schedule change above; minimum jackpot PHP 50M (2016-2017), 49.5M (from 2017-10-15), 75M (current page) | Inferred from the archive and the current page; no official rule-change document retrieved |
| Target draw | Next draw after the dataset: Friday 2026-12-18 | Schedule |
| Official data source | https://www.pcso.gov.ph/SearchLottoResult.aspx (2016 onward) | Official |

## Probabilities (exact; tested in `tests/test_game.py`)

C(58,6) = **40,475,358** combinations. One ticket:

| Matches | Possible draws | Probability | Prize (current page) |
|---|---|---|---|
| 6 | 1 | 1 in 40,475,358 | Jackpot (minimum PHP 75,000,000, net of agent's commission), split equally among winners |
| 5 | 312 | 1 in 129,729 | Share of PHP 1,500,000 pool |
| 4 | 19,890 | 1 in 2,035 | Share of PHP 1,400,000 pool |
| 3 | 442,000 | 1 in 91.6 | PHP 100 fixed |
| 0-2 | 40,013,155 | | nothing |

Ticket price: PHP 25.00 per play, inclusive of 20% documentary stamp tax. Prizes above PHP 10,000 are taxed 20% (TRAIN Law). Historical prices and prize values before 2026-12-16 are not verified.

Expected matches per ticket under a fair draw: 36/58 = 0.6207. Probability a given number is drawn: 6/58 = 0.1034.
