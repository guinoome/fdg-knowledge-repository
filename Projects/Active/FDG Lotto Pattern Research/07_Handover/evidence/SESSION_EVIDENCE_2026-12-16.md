# Session evidence, 2026-12-16

This file holds the outputs, captured verbatim, of the checks the handover and the final report rely on. They were run on the project's working copy immediately before the final commit of 2026-12-16.

## Environment

    python 3.14.5, numpy 2.5.1, scipy 1.18.0, pytest 9.1.1

## Test suite: `python -m pytest -q -p no:cacheprovider`

    144 passed in 24.53s

## Ledger: `python -m lotto_lab verify --expected-n 14 --expected-head bf7b211296ed6f658b85def066555ce80d0564011bdbeb863e2e3f44dd15d1c1`

    {
      "n_entries": 14,
      "ok": true,
      "problems": [],
      "head_sha256": "bf7b211296ed6f658b85def066555ce80d0564011bdbeb863e2e3f44dd15d1c1"
    }
    exit 0

## Development predictions under the final code: `python 03_Backtesting/verify_dev_reproduction.py`

    code f7c6fe7364ea20abd0b8c1abbf3d50aa0878eb0f3aac0d302ba30ea71d9fbcca; development run code 69e1b896ae44a20edc4c123ff1b828318b0f44f50344f036d48e7440cb2e81d7
    46 variants checked; mismatches: none
    exit 0

## Commits before this one: `git log -5 --format="%h %cI %s"`

    d362d68 2026-12-16T02:19:49+08:00 Score confirmatory holdout and record prospective candidates for 2026-12-18
    14e1f1d 2026-12-16T02:17:28+08:00 Apply red-team review (deviation D2) before opening the holdout
    2718dcf 2026-12-16T01:24:18+08:00 Record development backtest, randomness audit and economics before opening holdout
    d4d19bd 2026-12-16T01:18:59+08:00 Pre-register Ultra Lotto 6/58 edge-validation protocol, dataset UL658-DS1 and harness
    6963d63 2026-12-16T00:42:22+08:00 Add FDG lotto pattern research collaborator handover

The times are local Manila time (UTC+8). 02:19:49 +08:00 is 2026-12-15 18:19:49 UTC, more than two days before the 2026-12-18 13:00 UTC cutoff.

- Pushes were confirmed with `git ls-remote` straight after each push. After the holdout commit the remote branch head was `d362d68b7882cc5b37d33dd4b45897a2d9ea7769`.
- A commit's timestamp is set by the committer. The independent record of *when* d362d68 reached GitHub is the branch's activity log on GitHub.
- Checks in this session ran in this order: the D2 commit 14e1f1d was confirmed on the remote (`14e1f1d3…`) before the holdout command ran, and the holdout ran before d362d68.

## Remote branch head now: `git ls-remote origin claude/fdg-lotto-pattern-validation-c69f9b`

    d362d68b7882cc5b37d33dd4b45897a2d9ea7769	refs/heads/claude/fdg-lotto-pattern-validation-c69f9b

## Second provider: `where codex`

    INFO: Could not find files for the given pattern(s).
    exit 1

Codex is not on this workstation's PATH, so the review was single-provider.

## Secret and personal-data scan of every other file in the project folder

The scan used `grep -rIlE`, excluding `.cache` and `__pycache__`. Patterns:
- e-mail addresses;
- the local Windows user name and home-directory paths;
- `api_key` / `api-key`, `token`, `password`;
- `sk-` style keys;
- PEM private-key headers.

    files matching: 0
