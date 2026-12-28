# ADR-001: An original library, inside the reviewer's app, synced as its own pack

**Status:** Accepted (owner's request of 2026-12-22; built 2026-12-24) · **Applies from:** app 0.2.0, library pack 1

> **Amended 2026-12-28.** Decision 2 ("one app, two doors") no longer holds. The owner asked for a reviewer app without the library, so the library left it in app 0.4.0 ([ADR-005](../../FEIS-Master-Plumber-Reviewer/decisions/ADR-005-reviewer-only-and-the-board-exam-simulation.md)). Decisions 1, 3 and 4 still describe the content and the app code kept in the tag `mpr-v0.3.0`.

## What the owner asked for

A project parallel to the Master Plumber Reviewer covering a list of 22 HVAC and MEP resources, reached from a main dashboard in the same app, with content that syncs. The list came from an advertisement for the "Nexora HVAC & MEP Engineering Library".

## Decision 1: write our own, copy nothing

That bundle is a commercial product of Nexora Design Lab (Pvt) Ltd ([site](https://www.nexoradesign.net/)). No licence to redistribute it was found, and putting its files or text in this public repository would be copying without permission.

Topics and calculation methods are free to use; another author's text, tables, spreadsheets and product names are not. So each of the 22 subjects was written fresh, under plain descriptive titles, from basic physics and from public or openly licensed sources. The bundle was not bought, opened or used as a source. Its name appears only in this record, to explain where the topic list came from.

## Decision 2: one app, two doors

The library lives in the existing app rather than a second one. The owner installs and updates one file, and both halves share the settings, theme and update check. The app opens on a dashboard. The reviewer keeps its own home screen and its data unchanged.

## Decision 3: calculators are content, not code

Calculators, trackers and checklists are written in the content files as formulas the app evaluates. New ones reach the phone by syncing, with no new app version. To keep that safe:

- the formula language can only do arithmetic. It cannot read files, use the network or run code, and it stops after a fixed amount of work;
- the content builder and the app evaluate formulas with separate programs that must give the same answers to a shared list of cases;
- every calculator carries three solved cases. The phone reworks all of them before it accepts a pack.

## Decision 4: the library is stored as a file, the owner's records in a database

The pack is replaced whole, so a file and its checksum are enough. The new file is saved first and the manifest last, so an interrupted update leaves the old version working. Projects, checklists and typed values sit in a separate database (`library.db`) that updates do not touch. A started checklist keeps its own copy of the questions, so a later pack cannot change a finished record.

## What this costs

- Two packs to publish instead of one.
- An engineer still has to review the content. Until then every screen says it is AI-checked only.
