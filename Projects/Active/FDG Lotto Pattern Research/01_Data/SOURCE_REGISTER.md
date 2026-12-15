# Official source register

| # | Source | URL | Used for | Retrieved | Status |
|---|---|---|---|---|---|
| S1 | PCSO, Search Lotto Draw Result by Date | https://www.pcso.gov.ph/SearchLottoResult.aspx | All draw results 2016-01-03 to 2026-12-15 (game option "Ultra Lotto 6/58", 2016-01-01 to 2026-12-16) | 2026-12-15 16:51 UTC | Captured; raw table SHA-256 `20c9762fb541bb0773de133a1bc71d32efaf4edebf18d00186727171019557b0` |
| S2 | PCSO, Ultra Lotto 6/58 game page | https://www.pcso.gov.ph/Games/Lotto/UltraLotto658.aspx | Number range, draw schedule, ticket price, prize categories, tax note (`config/ul658.json`) | 2026-12-16 | Current rules only; read in browser, values transcribed |
| S3 | PCSO, Lotto Draw Results by Cotejo | https://www.pcso.gov.ph/Cotejo/CotejoSearch.aspx | Not used yet. Per-draw prize breakdown that would allow real historical prize amounts for 4- and 5-match tiers | - | Candidate source |

## Not available or not used

- **Draws before 2016.** The official search form starts in 2016. Ultra Lotto 6/58 ran before that; those draws are not in this dataset. Third-party archives exist but are unverified and were not used.
- **Independent cross-check.** No second source was compared against S1. The archive itself showed defects (2 duplicated rows, 3 rows out of date order), all logged in `DATA_QUALITY_REPORT.md`. A spot check of a sample of draws against PCSO's live draw announcements or Cotejo pages is an open action.
- **Tickets sold per draw, historical ticket prices, historical prize tables.** Not published in S1; treated as unknown.

## Access note

The PCSO site refuses scripted HTTP clients (its CDN returns 403), so S1 was captured through a browser. No bot-detection was bypassed. Re-capture procedure: open S1, select Ultra Lotto 6/58, set the dates, search, export the GridView table as TSV, and compare its SHA-256 with the capture record.
