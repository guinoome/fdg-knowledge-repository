---
document_id: FWIS-IMPL-0004
title: FWIS Verification Test Run Record
status: EVIDENCE_RECORD / NOT_AN_ACCEPTANCE_RECORD
owner: FWIS
created: 2026-12-07
source_commit_main: bf98cac
method: playwright-driven verify suites on a scratch copy of origin/main
---

# FWIS-IMPL-0004 — Verification Test Run Record

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)_Master_Index|FBPOIS]] → [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/01_FWIS/01_FWIS_Master_Index|01 FWIS]] → this record

**Purpose.** Record the result of running the four non-live FWIS verify suites on a dated, commit-pinned copy of `origin/main`. This is an evidence record only. It does not accept any FWIS specification and does not authorize any deployment.

**Package.** FBPOIS-GAP-0001 §4 P3 — FWIS test evidence.

## Run

| Item | Value |
|---|---|
| Date (local) | 2026-12-07 |
| Commit | `bf98cac` (`origin/main`, fetched 2026-12-07) |
| Scratch copy | `Projects/Active/FWIS` extracted via `git archive origin/main` into a temporary folder outside the repo |
| Runtime | Windows 11, Node.js 24.16, Playwright 1.61.1, Python 3.14 (static server on `:8792`) |
| Chromium | `ms-playwright/chromium-1228` (headless_shell) |
| Live sync suite | `verify/live-test.mjs` — **skipped**: requires an owner-supplied Supabase URL and anon key, outside the scope of this package (D9) |

## Results

| Suite | Harness | Pass | Fail | Notes |
|---|---|---|---|---|
| Smoke (`smoke-test.mjs`) | `index.html` | 117 | 0 | Manifest, service worker, icon resolution, offline storage, no console errors |
| Intake (`intake-test.mjs`) | `verify/intake-harness.html` | 74 | 0 | Classification, deduplication, cursor advance, per-source isolation, disposition, provider-agnostic engine |
| Module (`module-test.mjs`) | `verify/module-harness.html` | 53 | 0 | Module framework, role-aware availability, property scoping, IndexedDB persistence |
| Sync (`sync-test.mjs`) | `verify/sync-harness.html` | 34 | 0 | Soft-delete tombstones, conflict kinds, stale-revision refusal, two-device round trip |
| **Total (non-live)** | — | **278** | **0** | |

All four suite scripts exited 0. Stdout counts collected with `grep -c '^PASS'` / `'^FAIL'` on each suite's log.

## What this does and does not prove

- **Proves.** The four deterministic suites on `bf98cac` pass with no failures in this environment. The intake engine is exercised against the sample adapter (the reference implementation that a real provider adapter must behave like). The module framework and sync layer behave as their harness files declare.
- **Does not prove.** That any real provider adapter (Outlook, Gmail, Teams) works — those need Azure/Workspace registration and admin consent and are out of scope. That the live Supabase sync behaves end-to-end — `live-test.mjs` was deliberately skipped. That any FWIS specification is approved (FWIS specs remain Draft; see FBPOIS-GAP-0001 §4 D7).

## Baseline and next action

This record is the baseline that later FWIS changes should hold. The next material change to `Projects/Active/FWIS` should repeat the four suites on the same scratch-copy method and update this record with the new commit, numbers and any new or removed assertions.

`live-test.mjs` can only run after the owner decides D1/D9. When it does, append a second table here for that suite.

## Provenance

- Source commit: `bf98cac` (`origin/main`).
- Method: `git archive origin/main Projects/Active/FWIS | tar -x` into a scratch folder outside the repo; `npm install playwright@1.61` into that folder; `python -m http.server 8792` served the static copy; each `verify/<name>-test.mjs` was run with its default `FWIS_URL`.
- Record: this file lives in the repo so the next session finds it; the per-suite stdout logs do not.
