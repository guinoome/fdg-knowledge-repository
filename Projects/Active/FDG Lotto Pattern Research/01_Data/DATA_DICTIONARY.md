# Data dictionary: `01_Data/processed/draw_history.csv`

One row per official draw, in draw-date order. Built by `python -m lotto_lab ingest` from the immutable raw table in `01_Data/raw/`. Never edit by hand: rebuild it.

| Column | Type | Description |
|---|---|---|
| game_id | string | `PCSO-UL658` |
| draw_id | string | `PCSO-UL658-YYYY-MM-DD`. The archive publishes no draw numbers, so the draw date is the identifier |
| draw_date | ISO date | Official draw date (archive gives M/D/YYYY) |
| weekday | string | Mon..Sun, derived from draw_date |
| rule_version | string | Schedule period inferred from the archive: `S1-FRI-SUN` until 2017-02-12, `S2-TUE-FRI-SUN` after |
| number_1..number_6 | integer 1-58 | Main numbers in the order PCSO publishes them (assumed, not verified, to be draw order) |
| sorted_combination | string | The six numbers ascending, zero-padded, dash-separated |
| bonus_number | empty | The game has no bonus number |
| jackpot_php | decimal | Jackpot shown in the archive for that draw, PHP |
| jackpot_winners | integer | Jackpot winners shown in the archive |
| source_url | string | Official page the raw table came from |
| source_table_sha256 | hex | SHA-256 of the raw table file |
| raw_row_index | integer | 1-based data-row number in the raw table (traceability) |
| retrieved_at | ISO datetime | Capture time of the raw table |
| verification_status | string | `OFFICIAL_ARCHIVE_CAPTURED`: read directly from the operator's archive and hash-verified. Not cross-checked against a second independent source |
| notes | string | Normalisations applied to this row (duplicate kept once, placed by date) |

Raw file `01_Data/raw/pcso_ul658_2016-01-01_2026-12-16.table.tsv`: the archive's results table exactly as displayed, tab-separated, header included (columns LOTTO GAME, COMBINATIONS, DRAW DATE, JACKPOT (PHP), WINNERS). Its capture record (`.capture.json`) holds the method and the in-page SHA-256 digests.

Dataset version and checksum: `01_Data/DATASET_VERSION.json`.
