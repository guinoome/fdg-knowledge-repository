# Architecture

## Shape

```
Compose screens ──> ViewModels ──> Repositories ──> Room DAOs ──> SQLite (mpr.db)
                                     │   ExamEngine (pure Kotlin: plan, allocate, score, time)
                                     │   PackValidator (pure Kotlin)
                                     ├─> SettingsRepository ──> DataStore (settings)
                                     └─> UpdateService ──> HttpsFetcher ──> raw.githubusercontent.com
```

One activity, Navigation Compose, manual dependency injection through `AppContainer` (created by `MprApplication`). No Hilt, Firebase, analytics or ads. Package `ph.fdg.feis.mpreviewer`.

| Layer | Files | Rule |
|---|---|---|
| Domain | `domain/Models.kt`, `domain/ExamEngine.kt` | No Android imports, so all of it is unit-tested on the JVM |
| Pack format | `data/pack/PackModels.kt`, `PackValidator.kt` | Mirrors `scripts/mpr_content.py`. A pack that fails here never reaches the database |
| Data | `data/db/*`, `ContentRepository`, `AttemptRepository`, `StudyRepository`, `SettingsRepository`, `UpdateService` | Every multi-row change runs in one Room transaction |
| UI | `ui/**` | Screens read state from ViewModels, and ViewModels call repositories |

**Two sections, one app.** `ui/dashboard` is the start screen. The library section is separate from the reviewer: `library/` (formulas, pack reader, sync, records) and `ui/library/` (screens). They share only the theme, the settings, the HTTPS fetcher and the update button. The reviewer's database is untouched by the library.

| Library part | Files | Rule |
|---|---|---|
| Formulas | `library/Formulas.kt` | Arithmetic only, with limits on work and depth. Must give the same answers as `scripts/expr.py` in the library project; both read one list of cases |
| Pack | `library/LibraryModels.kt`, `LibraryRepository.kt` | A pack is checked for size, SHA-256, links and formulas, and every solved calculator case is reworked, before it replaces the current one. The pack file is saved first and the manifest last |
| Working out | `library/LibraryCalc.kt` | Calculators, trackers, number entry and spreadsheet export, with no Android imports |
| Records | `library/LibraryDatabase.kt` (`library.db`, Room v1) | Projects, entries, typed values and checklists. A sync never writes here. A started checklist keeps its own copy of the questions |

**Live diagrams and live exams (0.3.0).** `live/` holds the content and the marking, with no Android imports except the database. `ui/live/` holds the drawings and screens.

| Live part | Files | Rule |
|---|---|---|
| Diagrams | `live/LiveTopics.kt`, `live/House.kt` | What can be changed, the formulas, the worked steps and the source of each of the ten diagrams |
| Exam tasks | `live/LiveExam.kt` | 14 kinds of value task and 13 kinds of house task. A seed gives the numbers. A finished task carries its own words, answer and solution, so an old exam always reads the same |
| Records | `live/LiveRounds.kt` (`live.db`, Room v1) | One row per live exam. One answer per task. A finished exam cannot be removed. It is a third database so that `mpr.db` and `library.db` did not have to change |
| Drawings | `ui/live/Pen.kt`, `WaterDrawings.kt`, `HouseDrawing.kt`, `ToolDrawings.kt` | Painted on a canvas from named values. The same drawing serves a diagram, an exam task and a calculator. While a task is open, a drawing shows only what is given |

The diagrams, tasks and calculator pictures are part of the app, not of a content pack, so new ones arrive with a new app version. A drawing changes only the canvas while it moves, about 30 times a second, and can be paused.

## Data model (Room v1, exported schema)

- **Content tables**, replaced on import: `topics`, `sources`, `questions` (with `active` and `pack_version`), `question_sets`, `content_releases` (one row per installed pack, with its SHA-256 and origin).
- **Learner tables**, never touched by an import: `attempts`, `attempt_items`, `bookmarks`, `question_reports`, `study_progress`.

`attempt_items` stores, per position, the question id, the **frozen option order**, the **frozen correct key**, the **content version** and a **snapshot of the whole question** (JSON) at the moment the attempt began. Scoring uses the frozen key, and the practice, exam and review screens show the snapshot, so a content update that arrives mid-attempt never changes what was asked, how it is scored or what the review shows. When the bank later holds a newer version, the review says so.

There is no `fallbackToDestructiveMigration`. A future schema change must ship a tested `Migration` in `AppDatabase.MIGRATIONS`.

## Critical behaviours

**Timer.** An attempt stores the wall-clock start, the `elapsedRealtime` start and `Settings.Global.BOOT_COUNT`. Within the same boot, time used is the monotonic difference, so changing the phone's clock neither adds nor removes time. After a reboot the monotonic anchor is gone, and the wall clock is the only reference left; the time used is checkpointed (`elapsed_floor_ms`) on every answer, every move between questions and every 15 s of the timer, so a reboot plus a clock set backwards cannot give time back. The screen recomputes the remaining time from the stored start several times a second; nothing counts down in memory.

**Submission exactly once.** `finish()` runs in a transaction and ends with `UPDATE attempts … WHERE id = ? AND status = 'IN_PROGRESS'`. Only the call that changes the row scores the exam and records progress. Manual submit, the timer reaching zero, and the start-up sweep (`finalizeExpired`) can race safely.

**Time-out.** Any answer arriving after time is up finalizes the attempt as timed out instead of being recorded. Elapsed time is capped at the limit.

**Resume.** Every answer, flag and current position is written as it happens. Reopening the app shows *Continue where you left off*, and an exam resumes with the same order and the true remaining time.

**Randomization.** A random exam is drawn by `ExamEngine.pickRandom`, weighted by the official topic shares (largest-remainder allocation that never over-asks a topic), from a seed. The plan is stored, so a resume never reshuffles. Displayed letters follow position, which means a shuffled option list still reads A, B, C, D.

**Content import.** `importPack` validates the bytes (size, SHA-256 against the manifest, format, channel, statuses, sources, quotes, forbidden phrases, markup), then in one transaction deactivates all questions and sets, upserts the new ones and records the release. A question absent from the new pack stays in the database as inactive, so old attempts can still show it. An invalid pack changes nothing.

**App versions.** See ADR-003: the same daily check reads this repository's release list and, if a newer signed build exists, Home and Settings offer its release page. The app never installs anything itself.

**Updates.** See ADR-002. Once a day, when auto-update is on: fetch `<base>/<channel>/manifest.json` (HTTPS only, capped at 64 KiB). If newer, fetch the pack (capped at the manifest size, at most 10 MiB), check the size and hash, then import. Failures leave content as it was and are shown in Settings.

## Privacy and security

- No account, analytics, ads or crash reporting. The only network requests are the daily update checks: the question pack and the library (raw.githubusercontent.com) and the app release list (api.github.com, see ADR-003). GitHub sees the phone's IP address when they run, as the About screen says.
- `HttpsFetcher` refuses non-HTTPS URLs and redirects away from HTTPS, and caps response sizes.
- Imported packs are data only: text is rendered as plain text, and the validator rejects markup and control characters.
- Android backup includes the database and settings (as the About screen discloses), so a phone restore keeps the learner's history.

## Testing

| Level | Where | Covers |
|---|---|---|
| Content | `scripts/tests` (Python) | Validator rules, recalculation, pack build and import |
| Unit (JVM) | `ExamEngineTest`, `PackValidatorTest` | Plan, shuffle determinism, allocation, scoring, timer across clock change and reboot; malformed, tampered and dishonest packs |
| Database (Robolectric) | `RepositoryTest`, `UpdateServiceTest` | Upgrade keeps history and frozen keys; double submit; time-out; expiry after reboot; resume; practice progress; update download, tamper, offline and channel cases |
| Library (JVM and Robolectric) | `LibraryCalcTest`, `LibraryStorageTest` | Same formula answers as the content builder; all solved cases; trackers against hand figures; strict number entry; safe spreadsheet export; download, tampered and wrong packs, damaged saved copy, offline; projects and checklists kept |
| Live (JVM and Robolectric) | `LiveExamTest`, `LiveRoundsTest`, `DrawingsTest` | Every value task reworked a second way from its own words, over 1,500 seeded exams; every answer reachable; the clock, marking and storage; every drawing painted in light and dark at the ends of its range, and every handle read back |
| UI (Robolectric + Compose) | `AppFlowTest` | Real app offline: dashboard; a guide, a calculator, an RFI and a checklist; then study a question with feedback and source, leave and see resume, take and submit an exam, see results |
