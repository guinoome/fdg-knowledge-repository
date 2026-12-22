# ADR-001: Local-first native Android app with a bundled, versioned question pack

- **Status:** Accepted for the first slice (2026-12-22). Recorded by Claude Code (Opus 5.5, TOP-TIER ALTERNATE). Founder review pending.
- **Context:** Brief FDG-EDU-MP-APP-001 asks for a reviewer that works offline, keeps exam state through interruptions, never loses history on content updates, and needs no accounts. The learners are tradespeople and engineers on mid-range phones, often with poor connectivity.

## Decision

1. **Native Android**: Kotlin, Jetpack Compose (Material 3), Room, DataStore and Navigation Compose. minSdk 26, targetSdk 35.
2. **All study and exam data lives on the phone** in one SQLite database. There is no server, account or analytics.
3. **Questions ship inside the APK** as a validated JSON pack, imported on first start, so the app works with no network at all.
4. **Pure-Kotlin domain core** (`ExamEngine`, `PackValidator`), so the rules that decide scores and accept content are tested on the JVM.
5. **Manual dependency injection** (`AppContainer`) instead of Hilt, to keep the build small and the graph obvious.
6. **Frozen attempt snapshots**: each attempt item stores its option order, correct key and content version.
7. **No destructive migrations**: schema changes ship tested migrations.

## Alternatives considered

- *Web app or PWA*: simpler to distribute, but offline storage, timer reliability across reboots and background limits are weaker, and the brief names Android.
- *Flutter or React Native*: no benefit for a single-platform first slice, and more tooling for the same result.
- *Server-backed bank*: enables central analytics, but it needs accounts, hosting, a privacy regime and connectivity. Postponed until a real need exists.

## Consequences

- A content fix needs a new pack (ADR-002), not an app release.
- Each device's history is local. Moving phones depends on Android backup.
- Adding a server later means adding a sync layer, not rewriting the app.
