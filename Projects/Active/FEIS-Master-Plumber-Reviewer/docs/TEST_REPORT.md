# Test report

**Date:** 2026-12-24 · **Branch:** `claude/feis-mpr-build` · **Status:** technical pass on CI. No user acceptance yet. Not yet run on a physical phone: the owner runs [PHONE_TEST_CHECKLIST.md](PHONE_TEST_CHECKLIST.md) on their own phone. Release 0.2.0 is published for that test.

These are the results the runs actually produced. Nothing here was predicted or copied from elsewhere.

## Where the tests ran

This PC could not run Gradle. Windows had committed 23.44 of 23.86 GB of memory, 0.31 GB of RAM was free, and the Gradle daemon crashed at start-up even with a 640 MB heap. Everything therefore runs on GitHub Actions: `ubuntu-latest`, Temurin JDK 17, Gradle 8.11.1 from the checksum-pinned wrapper, and Robolectric SDK 34. The workflow is [`.github/workflows/feis-mpr-ci.yml`](../../../../.github/workflows/feis-mpr-ci.yml). It has read-only permissions and uploads test reports only, never an APK.

Results are read without signing in, through the public check-run annotations, which `scripts/ci_summary.py` writes:

```
https://api.github.com/repos/guinoome/fdg-knowledge-repository/actions/runs?branch=claude/feis-mpr-build
https://api.github.com/repos/guinoome/fdg-knowledge-repository/check-runs/<job id>/annotations
```

## Run history

| Run | Commit | Question bank | Build | Tests | Lint | What happened |
|---|---|---|---|---|---|---|
| 50947436689 | 3a0b946 | pass | pass | did not compile | skipped | `AppFlowTest.kt:4` imported `SemanticsMatcher.and`, which is a member function, not a top-level one. Fixed by removing the import. |
| 50948201341 | 66503f3 | pass | pass | 42 pass, 1 fail | skipped | `AppFlowTest` failed: "setCurrentState must be called on the main thread". Screen coroutines waited on Room and then navigated from a Room worker thread. Fixed by pinning those launches to `Dispatchers.Main.immediate`. |
| 50949126929 | 6b5f8f3 | pass | pass | **43 pass, 0 fail** | 0 errors | First fully green run. |
| 50950144656 | 86ff812 | pass | pass | **46 pass, 0 fail** | 0 errors, 44 warnings | Fixes from the independent review, plus three new tests. |
| 50950966539 | 671a052 | pass | pass | **46 pass, 0 fail** | 0 errors, 43 warnings | Room schema v1 committed. The new step "Database schema matches the committed baseline" passes. |
| 50958453295 | 04eabaf | pass | pass, debug and release | **51 pass, 0 fail** | 0 errors, 43 warnings | Install from GitHub Releases: env-only release signing, the in-app check for a newer app version (5 new tests), and the release variant now built on every run. |
| 50971367385 | 61507c0 | pass | pass, debug and release | **56 pass, 0 fail** | 0 errors, 43 warnings | App 0.1.1 and pack 2: instant checking in exams, 123 questions, the question generator. |
| 51420998320 | 1b647ee | pass | did not build | not run | not run | First commit of the dashboard and the HVAC & MEP Library. Two icons used a theme colour this app does not have (`?attr/colorControlNormal`). Fixed by removing the tint. |
| 51455772747 | 25ad1ed | pass | pass, debug and release | 68 pass, 1 fail | not run | `AppFlowTest` stalled when the "New project" name box opened. See "The dialog stall" below. |
| 51457162419 | 8eba78d | pass | pass, debug and release | 68 pass, 1 fail | pass | Same failure. Build, tests and lint now run side by side. The library's database schema v1 is committed. |
| 51459969292 | 2b8c258 | pass | pass, debug and release | **69 pass, 0 fail** | pass | App 0.2.0 and library 1. The new job "HVAC and MEP library" passes too. |
| 51462082045 | c1c14a2 | pass | pass, debug and release | **69 pass, 0 fail** | pass | The double-tap fixes. Version 0.2.0 is built from this commit. |

Run 50958453295 produced `app-debug.apk` (11,296,473 bytes, SHA-256 `dfa795deb1c796ccbebec6249d02d0642352e3f5cc9623f641524e8c9826ac2d`) and `app-release-unsigned.apk` (7,776,560 bytes, SHA-256 `ea72a271f3c950f483ec4b247cdda00a2771b09d117b92f52c63e75246f7cc05`). Neither was uploaded or distributed. The unsigned release build cannot be installed; installable builds come only from the release workflow.

## What the Android tests cover

The table describes the 51 tests of 0.1.0. Version 0.1.1 adds five: three in `RepositoryTest` (an exam answer is marked at once, then locked and counted once; checking after time runs out; checking while the exam is being submitted) and two in the new `ComponentsTest` (option marks, squares and cubes). `AppFlowTest` now follows the check-as-you-go exam.

| Class | Tests | Kind | Covers |
|---|---|---|---|
| `ExamEngineTest` | 14 | JVM | Same seed gives the same frozen order. Authored order is kept when shuffling is off. Shuffled options are permutations that keep the key. Allocation follows the official topic weights, redistributes shortfalls and never exceeds what exists. Random picks are deterministic, distinct and weighted. Unanswered counts as wrong. An empty score is 0, not NaN. The timer ignores clock changes within a boot, falls back to the wall clock after a reboot, never goes negative, and keeps the recorded time used when the clock is set back after a reboot. Labels follow display position. |
| `PackValidatorTest` | 12 | JVM | The bundled pack is valid. Rejected cases: wrong checksum, wrong channel, an unreviewed question on the release channel, a too-new pack, garbage bytes, a law question without its quote, forbidden "board exam" or PRC phrases, markup, a correct option that is not an option, non-HTTPS links. Manifest rejections: path traversal, bad hash, zero size, unknown channel. |
| `RepositoryTest` | 14 | Robolectric with in-memory Room | The bundled import is complete and idempotent. An invalid pack changes nothing. A release pack with unreviewed questions is refused. A content upgrade keeps history, bookmarks and frozen keys, and an open attempt keeps showing the question as it was asked. A channel round trip never reinstalls an older pack. Eight concurrent submits finish exactly once. A time-out submits automatically and locks answers. Changing the phone clock neither ends nor extends an exam. An expired exam is closed at the next start, even after a reboot. A reboot with the clock set back gives no time back. Resume keeps position, order, answers and flags. Practice records the first check, a retry and progress. Unanswered exam questions land in Needs Review. Discard removes only open practice. |
| `UpdateServiceTest` | 5 | Robolectric with a fake network | A newer pack is downloaded, verified and imported. The same version is up to date without being downloaded. A tampered pack is refused and nothing changes. An unpublished channel, being offline and a bad manifest are each reported. A manifest that claims another channel is refused. |
| `AppUpdateCheckerTest` | 5 | JVM with a fake network | A newer release is offered with its page, and the same or an older build counts as current. The highest of several builds wins. Ignored: drafts, other projects' tags, a file name that disagrees with its tag, an APK with no build number, a release with no APK, pages or files outside this repository, and non-version tags. Offline, an HTML error page and a missing list are reported, never thrown. |
| `AppFlowTest` | 1 | Robolectric with Compose UI on the real `MainActivity` and an offline network fake | First start installs the bundled pack. The disclaimer is shown. Study by topic: start, see "Question 1 of", pick option A, Check answer, see the explanation and source. Back out to "Continue where you left off". Mock and random exams: start a random exam, answer, open the navigator, submit and confirm. The results show the topic breakdown and the labelled practice pass mark. |

Version 0.2.0 adds thirteen: nine in `LibraryCalcTest` and four in `LibraryStorageTest`, described in the [library's test report](../../FEIS-HVAC-MEP-Library/docs/TEST_REPORT.md). `AppFlowTest` now starts at the dashboard and walks through the library before the reviewer.

### The dialog stall

Compose's test tools never go idle in Robolectric while a dialog holds a text field. Run 51458738702 tried it in separate jobs: a bare dialog with a plain text box stalled for the full 60 seconds, and the "Report a problem" dialog that 0.1.1 already ships ran the test out of memory. The same text box outside a dialog did not. On real Android the boxes work: the emulators type into "New project" and "Start a check". So the app was left as it is. The simulated walk creates its project and check through the app's own storage, and **the name boxes themselves are covered only by the emulator walk.**

### The double taps

Reading the code before the release showed that a screen still takes taps while it slides away. A second quick tap could therefore close two screens, save an entry twice, or start two exams. The first and last were also in 0.1.1. `AppFlowTest` now double-taps Back, Save and both start buttons.

Run 51462089681 repeated that test three times, each time with one safeguard taken out. All three failed where they should:

| Safeguard removed | Where the test failed |
|---|---|
| Only the top screen reacts | The dashboard did not come back after a double tap on Back |
| Save acts once | The project never showed exactly one open RFI |
| Start acts once | "a double tap starts one practice session expected: 1 but was: 2" |

The Create button in the name boxes has the same safeguard, but no test double-taps it, because of the dialog stall above.

## Question bank checks (job "Question bank", and locally)

- `validate_content.py`: PASS. 126 questions (123 packed, 3 drafts held back), 12 sources, 9 sets, 0 errors and 0 warnings.
- `recalc_checks.py`: PASS. All 79 calculation checks recompute the keyed answer within tolerance.
- `scripts/tests`: 30 tests, OK. The new ones make up to 25 questions from each of the 32 templates and validate them all, show that a wrong answer is caught, simulate 26 weekly runs with no repeated id, and check that a broken bank is refused.
- The 18 new law questions: every RA 1378 quote was matched by script to the PRC-hosted text; the two IRR quotes were read from the scanned pages 7 and 8.
- Reproducibility: the bundled pack is byte-identical to a fresh build from the sources (`git diff --exit-code` on `content/dist` and the app assets).

## Lint

Runs 50950966539 and 50958453295 each found 0 errors and 43 warnings.

| Warning | Count | Notes |
|---|---|---|
| `GradleDependency` | 39 | Newer library versions exist; for example, Compose BOM 2026.12.00 is available against the 2024.12.01 used. |
| `AndroidGradlePluginVersion` | 3 | AGP 9.5.3 exists against the 8.7.3 used. |
| `OldTargetApi` | 1 | `targetSdk` is 35. |

Run 50950144656 also had one `ObsoleteSdkInt`: the `mipmap-anydpi-v26` folder name was redundant with minSdk 26. It was renamed to `mipmap-anydpi` and is gone in 50950966539.

The versions are pinned on purpose for this slice. Upgrading AGP, Compose and `targetSdk` together is one bounded task before any Play release, because Play sets the target API level it accepts.

## Independent review

A fresh-context reviewer, from the same provider, read the import and update surface, exam integrity and data safety. It found two important defects and four minor ones. All six are fixed in commit 86ff812, and the new tests above cover them:

- An open attempt could show revised text against the frozen key.
- A file import could switch channel silently, and a channel round trip could reinstall an older pack.
- Pack validation ran on the main thread.
- A storage error at start-up could crash the app on every launch.
- Downloads had no overall deadline.
- The Room schema was not committed. It is now committed (`app/schemas/.../1.json`, SHA-256 `189706bc…bfe5`), and CI fails if the exported schema drifts from it.

The reviewer judged the HTTPS-only fetch, size caps, path handling, transactional import, exactly-once finish, answer locking, backup rules and manifest permissions sound.

## Release 0.1.0 on emulators

Run 50965748802 installed the published file on clean emulators and used it with `scripts/emulator_smoke.py`: `feis-mpr-0.1.0-vc1.apk`, 7,784,572 bytes, SHA-256 `307b748abfa28d1892ef3b33c6baf5eeb8372f39db59c7c16fad9cfa373de962`. The public download has the same hash.

| Android | Result |
|---|---|
| 8.0 (API 26) | 9 of 9 steps pass |
| 14 (API 34) | 9 of 9 steps pass |
| 15 (API 35) | 9 of 9 steps pass |

The steps: install; first start loads 41 questions; the disclaimer is shown; a study answer is checked with its explanation; a study session survives a force-stop; a timed exam starts; the exam and its answer survive a force-stop; submitting shows results by topic; installing the same build over the app keeps the history. No app crash was logged.

- GitHub built the APK unsigned from the tagged commit, and it was signed on the owner's PC because the signing secrets were not set. Before the emulator runs, CI checked the signer and that all 128 files in the APK matched its own build.
- An earlier trial run failed on Android 15 because the script ignored buttons in the bottom 10% of the screen. The app was correct, and the script now allows the bottom 7%.
- The Android 8 run tried to switch the network off, but its screenshot still shows a Wi-Fi icon, so **offline use is not proven** by it.

Known defect in 0.1.0: the bookmark star looks filled whether or not the question is bookmarked (`PracticeScreen.kt` uses `Icons.Outlined.Star`, which is drawn filled). Bookmarking itself is a separate function and was not exercised here.

## Release 0.1.1 on emulators

Run 50972793253 used the signed file that was then published: `feis-mpr-0.1.1-vc2.apk`, 7,809,204 bytes, SHA-256 `7147731b081e60100ac1885172f790d9a5837035fb373ba07ebb682c1ba5f11f`. `scripts/emulator_smoke.py` first finished an exam in the published 0.1.0, then installed 0.1.1 over it.

| Android | Result |
|---|---|
| 8.0 (API 26) | 10 of 10 steps pass |
| 14 (API 34) | 10 of 10 steps pass |
| 15 (API 35) | 10 of 10 steps pass |

The steps: an exam is finished in 0.1.0; 0.1.1 installs over it and loads 123 questions; the earlier exam is still in the history; the app opens with the network off; a study answer is checked with its explanation; the study session survives a force-stop; exam answers are marked at once with the explanation; the running score survives a force-stop; submitting shows results by topic; both exams are in the history.

- **Offline use is now shown on emulators.** The script checks that the phone has a network, switches it off, and confirms twice (before studying and at the end) that Android reports no network and the emulator's gateway no longer answers.
- An earlier round (50971428176) passed on Android 14 and 15 and stopped on Android 8, because that version has no airplane-mode command and the network stayed on. The script now uses a second method there. This also confirms that the 0.1.0 run on Android 8 was not offline.
- The bookmark star defect noted for 0.1.0 is fixed: an unmarked question shows an outline.

## Release 0.2.0 on emulators

Run 51462892908 tested the signed file and published it only after every check had passed. `feis-mpr-0.2.0-vc3.apk` is 8,096,183 bytes, SHA-256 `747d68179800b8a8dcd6586834190d4220cd5fb1a3121cb73c7fa9745ee35ad9`, built from `c1c14a2`. The public download was then fetched again and is the same file.

| Check | Android 8 | Android 14 | Android 15 |
|---|---|---|---|
| Update: take an exam in the published 0.1.1, install 0.2.0 over it, keep the history, then study and take an exam with the network off | 10 of 10 | 10 of 10 | 10 of 10 |
| Library, with the network off | 3 of 3 | 3 of 3 | 3 of 3 |
| Sync: new library and new questions downloaded over the real network, then opened with the network off | pass | pass | pass |

The sync row used a test build of the same code, pointed at a throwaway branch and signed with a throwaway key. Everything else used the published file. Earlier rounds failed only because of the test script: it checked the network before the emulator had connected, and Wi-Fi came back by itself on Android 8. Both are fixed in `scripts/emulator_smoke.py`.

## The weekly job

Run 50971441635 rehearsed `feis-mpr-weekly.yml` on a throwaway branch: the same file, with only its trigger and branch name changed. It added ten questions, passed every check and the app's tests, and pushed pack 3 (133 questions). The pushed pack matched its checksum, and no earlier question was changed or removed. That branch was deleted. **The schedule itself has not run**, because GitHub runs schedules only from `main`.

## Not covered yet

- **A real phone.** Not run. The emulators do not prove TalkBack, touch comfort or performance on a mid-range phone.
- **The tag-triggered release workflow.** `feis-mpr-release.yml` ran once (50963048256) and stopped, as designed, because the signing secrets were missing. Its signing and publishing steps have not run. R8 shrinking is off by decision ([ADR-003](../decisions/ADR-003-sideloaded-releases-from-github.md)).
- **A download from `main`.** Phones look for new content on `main`, so it can work only after the merge. The same download, over the real network, is tested on emulators from a throwaway branch (release 0.2.0 above).
- **Migration tests.** There is only schema v1 so far. The first schema change must add a `room-testing` migration test against the committed v1 schema.
