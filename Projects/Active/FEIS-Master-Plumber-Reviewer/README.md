# FEIS Master Plumber Reviewer

An offline Android study and exam-practice app for the Philippine Master Plumber Licensure Examination, built under FEIS (FDG Engineering Intelligence Systems) from brief FDG-EDU-MP-APP-001.

Since version 0.2.0 the app opens on a **dashboard** with two sections: this reviewer, and the [HVAC & MEP Library](../FEIS-HVAC-MEP-Library/README.md), a parallel project with its own content, tests and version number.

> **Independent study aid.** Not affiliated with, endorsed by, or approved by the Professional Regulation Commission (PRC) or the Professional Regulatory Board for Master Plumbers. Every question is original and cites its source. None is a past board examination question. Exam length, time limit and pass mark are practice settings, not the official rules.

## Status (2026-12-28)

| Area | State |
|---|---|
| App | Version 0.3.0 is published, as a preview. Built and tested on GitHub's CI runners (see [docs/TEST_REPORT.md](docs/TEST_REPORT.md)). Phone test pending: see the [phone test checklist](docs/PHONE_TEST_CHECKLIST.md). |
| Question bank | 123 questions in the **preview** channel, all `ai_checked`. **None approved.** No licensed Master Plumber has reviewed them yet; `scripts/review_sheet.py` prints a check sheet for one to go through and sign. 64 are calculations with generated numbers. A weekly job adds ten more once this is on `main` ([how and why](decisions/ADR-004-instant-checking-and-a-growing-bank.md)). |
| HVAC & MEP Library | 22 titles, 24 calculators, 6 trackers and 8 checklists, all AI-checked. **Not reviewed by a licensed engineer.** See [its README](../FEIS-HVAC-MEP-Library/README.md). |
| Release channel | Empty until a qualified reviewer approves questions. |
| Distribution | Personal project, no app store. Signed APKs are published on this repository's Releases page under tags `mpr-v*` ([how](docs/RELEASING.md), [why](decisions/ADR-003-sideloaded-releases-from-github.md)). |

## What a learner can do

- **Study by topic.** Pick a topic and a filter (all, unanswered, missed, bookmarked, needs review, random). Answer, then *Check answer* shows right or wrong at once, followed by the explanation, given data, assumptions, formula, worked steps, why each wrong option is wrong, and the source with its exact locator. Bookmark, report a problem, retry, skip.
- **Take a timed exam.** A random exam weighted by the official topic shares, a fixed mock set, or a topic exam. The countdown survives closing the app and restarting the phone. *Check answer* marks each answer right or wrong at once, with the explanation and calculations, and a running count shows progress. The exam submits itself when time runs out. Questions can be flagged and reached from a navigator.
- **Play with live diagrams.** Ten moving drawings: a whole house, a trap and its vent, drain slope, water pressure, a reducer, a pipe offset, a tank, a pump, a hot pipe and a roof in the rain. Drag, slide or tap, and the numbers and worked steps follow. Explanations of matching questions offer the drawing in place.
- **Take a live exam.** Answer on the drawing: set a slope, turn a needle, fill a tank, tap the fault in a house, tap the way the waste water takes. 27 kinds of task, with new numbers every time. Each is marked at once with the solution, points and a run count, with or without a clock.
- **Review.** Results show the score against the practice pass mark, a per-topic breakdown, and a full review filtered by wrong, unanswered or flagged. One tap practises the missed questions.
- **Track progress.** History of exams, a score trend, accuracy by topic, weak topics, and a needs-review count.
- **Use the HVAC & MEP Library.** Read 11 design guides, work out ducts, pumps, cooling loads, pools and stairwells, keep bills of quantities, RFIs, price lists and job costs, and run maintenance checklists. Every calculator has a picture or a bar chart of its answer, and sliders. Trackers can be saved as a spreadsheet file or shared as text.
- **Stay current.** Once a day, when online, the app checks this repository for newer questions and library content, verifies the checksum, validates each pack and installs it in one step. History, bookmarks, notes and projects are kept. A pack file can also be imported by hand. The same check looks for a newer app version and, if there is one, offers its download page.

No account, no ads, no analytics. Everything stays on the phone. The only network requests are the daily update checks (questions, library and app version), which can be turned off.

## Repository layout

```
app/                      Android app (Kotlin, Jetpack Compose, Room, DataStore), for both sections
content/
  topics.json             The four exam subjects and their official weights
  questions/*.json        Question bank, one file per subject
  questions/_candidates/  Drafts that are not yet allowed into any pack
  sets/sets.json          Topic sets, mock exams, mixed set
  sources/                Source register (sources.json + source-register.md)
  release.json            Pack version, disclaimer and notices
  dist/<channel>/         Published packs the app downloads (manifest.json + pack-vN.json)
schemas/                  JSON Schemas for questions and sets
scripts/                  validate_content, recalc_checks, build_pack, import_content, generate_questions, ci_summary
decisions/                Architecture decision records
docs/                     Requirements, architecture, governance, design, discovery and test reports
```

## Working on the question bank

```bash
python scripts/validate_content.py                     # structure, sources, quotes, forbidden claims
python scripts/recalc_checks.py                        # recomputes every numeric answer
python -m unittest discover -s scripts/tests           # content tool tests
python scripts/import_content.py staging.json          # dry run: what an import would change
python scripts/import_content.py staging.json --apply  # add new questions
python scripts/generate_questions.py --count 10        # dry run: new numbers for the calculation templates
python scripts/build_pack.py --channel preview --bundle  # publish the preview pack and bundle it
python scripts/review_sheet.py check.html              # printable check sheet for a licensed Master Plumber
```

Publishing a changed pack means bumping `pack_version` in `content/release.json`, rebuilding, and committing `content/dist/`. Phones pick it up within a day once it reaches `main`. See [docs/CONTENT_GOVERNANCE.md](docs/CONTENT_GOVERNANCE.md) for who may change a question's review status.

## Installing on a phone

On an Android 8+ phone, open this repository's **Releases** page, open the newest *Master Plumber Reviewer* release, and tap its `.apk`. Allow the browser to install apps when Android asks. Later versions install over it and keep your history. The [phone test checklist](docs/PHONE_TEST_CHECKLIST.md) walks through installing and checking every feature.

## Building the app

Requires JDK 17+ and the Android SDK (platform 35, build-tools 35.0.0).

```bash
./gradlew assembleDebug          # app/build/outputs/apk/debug/app-debug.apk
./gradlew testDebugUnitTest      # JVM, Robolectric database and Compose UI tests
./gradlew lintDebug
./gradlew assembleRelease        # unsigned unless the signing environment is set; see docs/RELEASING.md
```

The wrapper pins Gradle 8.11.1 and checks the distribution's SHA-256. CI runs all of the above and the content checks on every change ([workflow](../../../.github/workflows/feis-mpr-ci.yml)).

## Documents

- [Product requirements and acceptance status](docs/PRODUCT_REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md) and decisions [ADR-001](decisions/ADR-001-local-first-android-architecture.md), [ADR-002](decisions/ADR-002-content-channels-and-updates.md), [ADR-003](decisions/ADR-003-sideloaded-releases-from-github.md)
- [Content governance](docs/CONTENT_GOVERNANCE.md) and the [source register](content/sources/source-register.md)
- [Design system and accessibility](docs/DESIGN.md)
- [Discovery report](docs/DISCOVERY_REPORT.md), [test report](docs/TEST_REPORT.md) and [phone test checklist](docs/PHONE_TEST_CHECKLIST.md)
- [Releasing the app](docs/RELEASING.md)
- [Changelog](CHANGELOG.md)

## Licence

Code: Apache License 2.0, unless a file says otherwise. Question text and explanations: original FDG work. Cited laws and regulations remain public documents of the Government of the Philippines. Cited textbooks keep their own licences and are referenced, not reproduced.
