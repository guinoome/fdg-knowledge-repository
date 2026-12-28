# Changelog

Library packs follow `pack_version` in `content/library.json`.

## 2026-12-28: a project of its own

- The library left the Master Plumber Reviewer app in its version 0.4.0. The content and pack 1 did not change.
- The builder no longer writes a copy into the app, and the checks run in their own workflow, `feis-hvac-library-ci.yml`.

## Pack 1 (preview) — 2026-12-24

First version, built into app 0.2.0.

- 22 titles: 11 guides, 7 calculator sets, 4 templates and checklists.
- 24 calculators with their method, assumptions and warnings; 6 trackers; 8 maintenance checklists.
- 10 sources, each with its edition, link and what it was used for.
- Every calculator is worked out a second, separate way in the tests, and carries three solved cases that the phone must reproduce before it accepts a new pack.

Not reviewed by a licensed engineer.
