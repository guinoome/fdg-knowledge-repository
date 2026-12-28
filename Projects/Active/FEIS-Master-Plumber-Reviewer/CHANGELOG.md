# Changelog

All notable changes to the FEIS Master Plumber Reviewer. App versions follow `versionName`; question packs follow `pack_version` in `content/release.json`.

## App 0.4.0, pack 3 (preview) — 2026-12-28

### Added
- **Board exam simulation.** The four subjects of the licensure exam in the order and hours of the PRC programme: 2, 6, 2 and 6 hours. The clock runs on while the app is closed, answers are marked at once, and the latest result stays beside each subject. After all four, the average with the official 10/40/10/40 weights. *2 min each* gives a quick version.
- A pace line in every timed exam: the time left for each open question.
- Pack 3: the four board subjects as question sets. The 123 questions are the same.
- The PRC programme in the source register.
- A printable check sheet for a licensed Master Plumber: every question as the app shows it, the 27 kinds of live exam task, and a sign-off page (`scripts/review_sheet.py`).

### Changed
- The app opens on the reviewer, with *Exam simulation* and *Practice problems* first. It says there when a newer app version is out.

### Removed
- **The dashboard and the HVAC & MEP Library**, with its calculators, trackers and checklists ([why](decisions/ADR-005-reviewer-only-and-the-board-exam-simulation.md)). Projects and checklists made in 0.3.0 are no longer shown. Their file stays on the phone. To keep them readable, save the trackers as spreadsheet files in 0.3.0 before updating.

### Verified
- GitHub Actions run 52320471309: 81 Android tests pass, 0 fail; the question bank checks pass.
- Run 52333243366: on Android 8, 14 and 15 emulators, the published APK updates 0.3.0 with its history kept, and the board simulation, live exam, study and exams work with the network off. See docs/TEST_REPORT.md.

### Known limits
- No licensed Master Plumber has approved a question or a live task.
- The subjects have 17 to 42 questions, so the board hours leave more time for each question than a full-length exam would.
- Not yet tested on a physical phone. New questions reach phones only once this is on `main`.

## App 0.3.0 (preview) — built 2026-12-24, published 2026-12-28

### Added
- **Live diagrams.** Ten moving drawings to drag, slide and tap: a whole house, a trap and its vent, drain slope, water pressure, a reducer, a pipe offset, a tank, a pump, a hot pipe and a roof in the rain. Each shows its numbers and its source, and eight of them the formula and worked steps.
- **Live exam.** Tasks answered on the drawing itself: 14 kinds that ask for a value and 13 on the house (name a part, find the fault, follow the waste water). New numbers every time, marked at once with the solution, points, runs of right answers, an optional clock and a retry of the kinds that went wrong. Finished exams are in the history.
- **See it live.** Explanations in study, exams and reviews open the matching drawing in place.
- **Calculator pictures.** All 24 library calculators show a moving drawing or a bar chart of the answer, with sliders for the main values.

### Changed
- The reviewer's home screen has a *Live practice* section, and the two Dashboard cards move a little. Everything stands still when the phone's animations are off.

### Verified
- GitHub Actions run 51480139629: 93 Android tests pass, 0 fail; the question bank and library checks pass.
- Run 52148078413: on Android 8, 14 and 15 emulators, the published APK updates 0.2.0 with its history kept, and the live diagrams, live exam, study, exams and library work with the network off. See docs/TEST_REPORT.md.

### Known limits
- No licensed Master Plumber has approved a question or a live task, and no licensed engineer has reviewed the library.
- Not yet tested on a physical phone. New content reaches phones only once this is on `main`.
- Leaving a timed live exam and coming back starts the open task's clock again.
- *Test yourself on this* under the house diagram always starts with the same five kinds of task.

## App 0.2.0, library pack 1 (preview) — 2026-12-24

### Added
- A dashboard as the first screen, with two sections: **HVAC & MEP Library** and **Master Plumber Reviewer**. The reviewer itself works as before.
- The [HVAC & MEP Library](../FEIS-HVAC-MEP-Library/README.md): 22 original titles with 24 calculators, 6 trackers and 8 maintenance checklists. It works offline, keeps typed values, projects and checklists on the phone, and can save a tracker as a spreadsheet file.
- Library content syncs like the questions: checked once a day, verified and tested on the phone before use. One button in Settings checks questions, library and app version together.

### Changed
- CI builds, tests and lints side by side, and checks the library project too.

### Fixed
- A quick double tap on Back closed two screens and could leave a blank one. Now only the screen on top reacts. (Also in 0.1.1.)
- A double tap on a start button began two exams or practice sessions and left the first unfinished in the history. (Also in 0.1.1.)

### Verified
- GitHub Actions run 51462082045: 69 Android tests pass, 0 fail; the question bank and library checks pass.
- Run 51462892908: on Android 8, 14 and 15 emulators, the published APK updates 0.1.1 with its history kept and works with the network off, and a test build downloads newer content for both sections. See docs/TEST_REPORT.md.

### Known limits
- No licensed engineer has reviewed the library, and no licensed Master Plumber has approved a question.
- Not yet tested on a physical phone. New content reaches phones only once this is on `main`.

## App 0.1.1, pack 2 (preview) — 2026-12-22

### Added
- Every exam now works like Study: *Check answer* marks the answer right or wrong at once and shows the explanation, given data, formula and worked solution. A checked answer is final. The timer keeps running.
- A running count of correct, wrong and unchecked answers, a progress bar, and check marks and crosses in the question list. Bookmark and report a problem from inside an exam.
- Pack 2: 123 questions (Plumbing Arithmetic 42, Plumbing Code 17, Sanitation, Design and Installation 33, Practical Problems 31). 18 new law and practice questions from RA 1378 and its 2024 rules, and 64 calculations from 32 new problem types matched to the 1995 syllabus. Two new mock exams, C and D.
- A weekly job that adds ten freshly numbered calculations, checks everything and publishes the new pack with no manual step. It starts once this is on `main`.

### Changed
- Squares and cubes read as m² and m³. Each question opens at its top.
- The emulator check installs the published 0.1.0 first, updates it, and then runs with the network off.

### Verified
- GitHub Actions run 50971367385: 56 Android tests pass, lint 0 errors; 123 questions valid, 79 calculations recompute, 30 tool tests pass.
- Run 50972793253: on Android 8, 14 and 15 emulators, the published APK updates 0.1.0 with its history kept, then works with the network off. The weekly job was rehearsed in run 50971441635. See docs/TEST_REPORT.md.

### Known limits
- No question is approved by a licensed Master Plumber yet.
- Not yet tested on a physical phone. The weekly schedule and the download of new packs start only once this is on `main`.
- The weekly job makes new numbers for known problem types. New problem types and law questions still have to be written.
- Real past board questions are not included, and will not be without written permission (ADR-004).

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
