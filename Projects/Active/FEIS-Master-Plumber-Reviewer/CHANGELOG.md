# Changelog

All notable changes to the FEIS Master Plumber Reviewer. App versions follow `versionName`; question packs follow `pack_version` in `content/release.json`.

## [Unreleased]

## App 0.1.0, pack 1 (preview) — 2026-12-22

### Added
- Offline Android app: home, study by topic with instant feedback, timed exam simulation (random, mock and topic exams), results with topic breakdown and full review, history with score trend and weak topics, settings and about.
- Persistent exam timer that survives app restarts, clock changes and reboots; single, atomic submission; automatic submission at zero.
- Validated, checksummed content packs, imported in one transaction; daily update check against `content/dist/<channel>/` on this repository; manual pack file import.
- Preview question pack v1: 41 original questions (Plumbing Arithmetic 10, Plumbing Code 11, Sanitation, Design and Installation 10, Practical Problems 10), all `ai_checked`, with 7 sets.
- Content tooling: validate, recalculate, build pack, import, CI summary.
- Tests: exam engine, pack validator, repositories, update service and an end-to-end UI flow; GitHub Actions workflow.
- Each attempt keeps a snapshot of every question as asked, so a content update mid-attempt never changes what is shown or scored.
- Imports never reinstall a pack older than one this phone already had on that channel; a file import moves the update channel with it.
- Exam time used is checkpointed, so a reboot plus a clock set backwards gives no time back.
- Room schema v1 committed as the migration baseline; CI fails if it drifts.
- Distribution without an app store: signed APKs on GitHub Releases (tag `mpr-v*`), checked against the committed signing certificate before publishing; the app shows when a newer version is out and opens its download page. Release builds run unshrunk, exactly the tested code.
- Phone test checklist and release guide.

### Verified
- GitHub Actions runs 50950144656 and 50950966539: 46 Android tests pass (JVM, Robolectric database, Compose UI), lint 0 errors; question bank 41/41 valid, 15/15 calculations recompute, 25 tool tests pass. See docs/TEST_REPORT.md.

### Known limits
- No question is approved by a licensed Master Plumber yet; the release channel is empty.
- Revised National Plumbing Code edition unresolved; code-provision questions held back.
- Not yet tested on a physical device.
