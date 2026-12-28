# ADR-005: Only the reviewer in this app, with a simulation of the whole board exam

**Status:** Accepted (owner's request of 2026-12-28) · **Applies from:** app 0.4.0, pack 3 · **Supersedes:** "one app, two doors" in the library's [ADR-001](../../FEIS-HVAC-MEP-Library/decisions/ADR-001-original-library-in-the-same-app.md)

## What the owner asked for

"The HVAC is not a reviewer, maybe that's in separate app. This app is all about reviewer or practice problems and real time exam simulations."

## Decision 1: the library leaves the app

- The dashboard, the library, its calculators, trackers and checklists are removed. The app opens on the reviewer.
- The library's content, checks and published pack stay in [its own project](../../FEIS-HVAC-MEP-Library/README.md). Its app code is kept in the tag `mpr-v0.3.0`.
- A separate HVAC app is **not** started. The owner said "maybe", and new software is on hold until this app is finished.
- Projects and checklists that someone made in 0.2.0 or 0.3.0 are no longer shown. Their file (`library.db`) is left on the phone and in its backup, never deleted. Version 0.3.0 can save trackers as spreadsheet files before the update.

## Decision 2: simulate the real exam, subject by subject

- The Commission's programme for July 11-12, 2026 gives four subjects over two days: Plumbing Arithmetic 8-10 a.m. (10%), Sanitation, Plumbing Design and Installation 11 a.m.-5 p.m. (40%), Plumbing Code 8-10 a.m. (10%), Practical Problems and Experiences 11 a.m.-5 p.m. (40%). The programmes of July 2025 and February 2026 say the same.
- Each subject is an exam of its own with those hours. Sitting one subject at a time is what the real exam does, and it is practical on a phone.
- The programme does not give the number of questions or the passing rating. So a subject uses all the questions the app has for it, up to 100, and the 70% mark stays a labelled practice setting.
- Each answer is still marked at once (ADR-004). That differs from the real exam, on purpose: the owner asked for it in every exam.
- The clock runs on while the app is closed. A subject that is still running is resumed, never started twice.
- With a result in all four, the app shows the average with the official weights, as a practice figure.

## Decision 3: the sessions are content, not code

The four subjects are question sets (`SET-BOARD-…`) in `content/sets/sets.json`. If PRC changes the hours, a new pack updates every phone.

## What this costs

- A subject with few questions leaves far more time for each than the real exam probably does. The *2 min each* choice is there for that, and the bank grows.
- Someone who used the library on the phone has to keep 0.3.0 or export first.
