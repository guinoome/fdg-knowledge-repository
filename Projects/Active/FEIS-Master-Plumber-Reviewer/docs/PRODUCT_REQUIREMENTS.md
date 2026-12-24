# Product requirements: FEIS Master Plumber Reviewer

Source brief: FDG-EDU-MP-APP-001 (founder, 2026-12-22). Status key: **Built**, meaning implemented with an automated test named in the evidence column; **Built (manual check pending)**, meaning implemented but not yet confirmed on a phone; **Open**.

## Users and job

A Filipino plumber or engineer preparing for the Master Plumber Licensure Examination wants to study each subject with instant, sourced explanations, practise under exam conditions, and see where they are weak. They have a mid-range Android phone, sometimes no signal, and little patience for sign-ups.

## Functional requirements

| # | Requirement | Acceptance | Status / evidence |
|---|---|---|---|
| F1 | Works fully offline from first launch | The bundled pack imports with no network; every screen works offline | Built: `RepositoryTest.bundledImportIsCompleteAndIdempotent`; `AppFlowTest` runs with no network |
| F2 | Study mode with instant feedback | *Check answer* shows the verdict, then the explanation, given data, assumptions, formula, steps, distractor notes and source | Built: `AppFlowTest` (verdict, explanation, source) |
| F3 | Previous / Next / Skip / Bookmark / Report / Retry in study | Each control acts on the current question | Built (manual check pending); retry covered by `practiceRecordsFirstCheckRetryAndProgress` |
| F4 | Topic practice filters: all, unanswered, missed, bookmarked, needs review, random | The filter changes the question pool; the count is shown before start | Built: `StudyRepository.applyFilter`, `practiceRecordsFirstCheckRetryAndProgress` |
| F5 | Exam simulation: random, mock set or topic exam, with configurable count and time | Random exams follow the official topic weights | Built: `ExamEngineTest.randomPickIsDeterministicDistinctAndWeighted`, `allocation*` |
| F6 | Countdown that survives closing the app, clock changes and reboots | Remaining time comes from stored anchors | Built: `timerIgnoresWallClockChangesWithinTheSameBoot`, `timerFallsBackToWallClockAfterReboot`, `changingThePhoneClockDoesNotEndOrExtendTheExam`, `recordedTimeUsedSurvivesARebootWithTheClockSetBack`, `rebootWithTheClockSetBackDoesNotGiveTimeBack` |
| F7 | Every exam answer can be checked at once; flags; navigator (changed 2026-12-22, [ADR-004](../decisions/ADR-004-instant-checking-and-a-growing-bank.md)) | *Check answer* marks it right or wrong, shows the explanation and calculations, and locks it; the header counts correct, wrong and unchecked; flagged state persists | Built: `RepositoryTest` (marked at once, locked and counted once; checking after time runs out; checking while submitting), `resumeKeepsPositionOrderAndAnswers`; `AppFlowTest` |
| F8 | Manual submit and auto-submit at zero, exactly once | Concurrent finishes produce one result | Built: `finishHappensExactlyOnce`, `timeoutSubmitsAutomaticallyAndLocksAnswers`, `expiredExamIsClosedOnNextStartEvenAfterReboot` |
| F9 | Results: score, pass/fail against a labelled practice pass mark, topic breakdown, full review | Review uses the key and the question text frozen at the start | Built: `contentUpgradeKeepsHistoryAndFrozenKeys` (key and snapshot); `AppFlowTest` results |
| F10 | History, trend, weak topics, needs review | Exams listed; weak topics shown when at least 3 answers fall below the pass mark | Built (manual check pending); `unansweredExamQuestionsLandInNeedsReview` |
| F11 | Resume an interrupted session | Order, answers, flags and position restored | Built: `resumeKeepsPositionOrderAndAnswers` |
| F12 | Frozen order for random exams | Same seed gives the same plan; stored per attempt | Built: `sameSeedGivesSameFrozenOrder`, `shuffledOptionsArePermutationsAndKeepTheKey` |
| F13 | Content updates never delete history | Removed questions are retired; attempts, bookmarks and progress survive | Built: `contentUpgradeKeepsHistoryAndFrozenKeys` |
| F14 | Validated import and update | Bad, tampered, wrong-channel, too-new or older-than-installed packs are refused and nothing changes | Built: `PackValidatorTest` (12 cases), `invalidPackChangesNothing`, `switchingChannelsNeverReinstallsAnOlderPack`, `UpdateServiceTest` (5 cases) |
| F15 | Automatic expansion of the bank | Daily check of the published manifest; manual *Check now*; file import | Built: `newerPackIsDownloadedVerifiedAndImported` |
| F16 | Configurable practice settings, clearly labelled | Count, minutes and pass mark are adjustable and called practice settings | Built (manual check pending) |
| F17 | No login, ads, analytics or cloud account | None present in the code or dependencies | Built: dependency list in `app/build.gradle.kts` |
| F18 | Independence disclaimer | On Home, About and every pack | Built: `AppFlowTest` asserts it on Home; validator requires it in packs |
| F19 | Updates without an app store | Signed APK releases on this repository's Releases page; the app shows when a newer build exists and opens its page; a new build installs over the old one and keeps history | Built: `AppUpdateCheckerTest` (5 cases); release workflow refuses wrong tag, lower build number, missing key or wrong signer. Install over an older build on a real phone: pending (checklist step 10) |

### Added on 2026-12-24 (app 0.2.0)

| # | Requirement | Acceptance | Status |
|---|---|---|---|
| F20 | A dashboard with two sections: HVAC & MEP Library and Master Plumber Reviewer | It is the first screen; both open from it; the reviewer keeps its history | Built: `AppFlowTest`; emulator update from 0.1.1 |
| F21 | The library covers the 22 requested subjects with original content | 11 guides, 7 calculator sets, 4 templates, each with sources and an AI-checked notice | Built: `test_all_22_items`. **Review by a licensed engineer: open** |
| F22 | Library content syncs to the phone | A newer pack is verified, tested and installed; a bad one changes nothing; the person's records are never touched | Built: `LibraryStorageTest`; real download on emulators from a test branch. From `main`: after the merge |

### Added after 0.2.0 (app 0.3.0)

| # | Requirement | Acceptance | Status |
|---|---|---|---|
| F23 | Live interactive graphics | Ten diagrams respond to dragging, sliders and taps; every library calculator has a picture or chart and sliders | Built: `DrawingsTest`; `AppFlowTest`; emulator walk `live` |
| F24 | A live exam answered on the drawings | Marked at once with the solution; new numbers each time; optional clock; points, runs, personal best, retry of missed kinds; kept in the history | Built: `LiveExamTest`, `LiveRoundsTest`; `AppFlowTest`; emulator walk `live` |
| F25 | The drawing beside the explanation | An explanation offers the matching diagram without leaving the exam | Built: `aQuestionOpensADrawingAboutTheSameThing`, `anExplanationOpensItsDrawingInPlace` |
| F26 | Earlier history untouched | The exam and library databases do not change | Built: a separate `live.db`; emulator update from 0.2.0 |

## Content requirements

| # | Requirement | Status |
|---|---|---|
| C1 | Every question has full metadata and source fields | Built: enforced by both validators |
| C2 | No fabricated code provisions or past board questions | Built: the RNPCP is not obtained, so no code-provision questions are packed; forbidden phrases are rejected |
| C3 | No copyrighted review-centre material | Built: owner materials are `locator_only` and never committed |
| C4 | Topic sets, mixed set, at least 2 mock sets, random sets from eligible questions | Built: 4 topic sets, 1 mixed set, 4 mocks of 20, random exams |
| C5 | Questions approved by a qualified reviewer | **Open.** All 123 are `ai_checked`. Needs a licensed Master Plumber |
| C6 | Plumbing Code (RNPCP) coverage | **Open.** Blocked on identifying and obtaining the authoritative edition |

## Non-functional requirements

| # | Requirement | Status |
|---|---|---|
| N1 | Accessible: 48 dp targets, AA contrast in both themes, never colour alone, TalkBack labels, scales with font size | Built: see [DESIGN.md](DESIGN.md). TalkBack pass on a device pending |
| N2 | Light and dark themes, in-app text size | Built |
| N3 | Reproducible build | Built: Gradle wrapper with pinned SHA-256; CI |
| N4 | Content pack under 10 MiB, import under 2 s on a mid-range phone | Pack is 106 KiB. Import time on a device not yet measured |
| N5 | No secrets in the repository; HTTPS only | Built |

## Out of scope for this slice

Accounts, cloud sync, leaderboards, payments, iOS, the Play Store listing, push notifications and AI tutoring.
