# FBPOIS pre-opening prototype — slice status

As of 2026-12-27. Source of record: `src/*.js`, `index.html`, `styles.css` in this folder.

## Founder decisions, 2026-12-27

> **Founder decisions, 2026-12-27.** (1) Users are hidden for now: one person sees and does everything; the user code stays, switched off. (2) The app has three sections, built in this order: Pre-opening (construction progress and punchlisting), Operations, Maintenance. (3) The theme changes from green to red. The interactive building stays. Source: Claude chat, 27 December 2026.

Scope the founder authorized on the branch `claude/project-thread-e3769a`: stages 1–4 with sample data, pushing each finished stage to that branch. Not authorized: a merge to `main`, a new APK on anyone's phone, or real hotel records.

## Done

### Stage 1 — Safe records (founder stages, 2026-12-27)
IndexedDB replaces the full-blob localStorage write. Each record and each photo is its own row, so a save of one item no longer rewrites every other photo. Photos are shrunk to 1 280 px on the long side and stored as JPEG blobs, resolved for `<img>` tags at render time. `src/db.js` `daysFromToday` now takes a record and returns real days until `dueOn`, so an item created with "due in 5 days" ages against the phone's own clock (Asia/Manila, UTC+8, no DST). A failed write (quota, disabled storage) does not lose what the user typed: the in-memory state keeps the change, every listener still fires, and a sticky "Not saved. Free some space, then try again." banner (`#save-failed` in `index.html`, styled in `styles.css`) comes up and clears on the next successful write. The migration reads the old `fbpois.preopen.slice1.v2` once, extracts any inline data-URL photo into the photos store, and sets the `stub.png` placeholder (build 5's camera-cancel bug) to null. The old blob is left in place.

Tests U01, U03, U04 and U06 (and a round-trip for U02) run from `tests_u1.html`, which exercises `DB._setNow`, forces a save failure, seeds the old blob to check the carry-over, and simulates a camera cancel. All six auto checks pass on Chrome at 2026-12-27. U02 (photo on reload) and U05 (comments survive an update) are the manual phone steps the master prompt lists.

Build 6 (`app-bundle.json` version `2026-12-27.1`). `prototype_android/make_bundle.py` globs `src/*.js`, so the new `store.js` and `photos.js` are included without a change to the script.

### Slice 1 — the headline screens + T06 flow
Building → Position → per-position Home → Folders → Record card → Report FAB. Hash router, localStorage store, moves table, 10 opening-gate calc, SVG building drawing. All 10 sample gate counts match 02§6.

### Slice 2 — tests, rooms, permits, decisions move; can-wait; windows light
Per-record Needs panel (photo, days, text, one-of, tech-of-dept, system), can-wait toggle for test/room/area/post/file/purchase, Rooms colour-light on the Chief's building SVG when released.

### Slice 3 — sample sign-in gate
`#!login` lists the 11 sample people grouped by position. Tap → `DB.signIn(id)` → home. Sign out on every home header → `DB.signOut()` → login. Persists a `signedIn` flag in localStorage.
This is a UI prototype gate, not real auth.

### Slice 5 — rest of Admin, one-page Summary, turnover, plant log, readings
Admin folders: Permits, Purchasing, People, Memos, Files, each with its Add FAB. Chief's Summary one-pager (days, rooms, blockers, late, permits waiting, decisions out, 10-gate dotted list). Duty Turnover folder with derived rows. Plant Supervisor's Plant and Readings folders from the machine/meter lists.

### Slice 6 (partial) — all floors detail view
`#!floors/<position>` on the five roles that see the full building. Shows every floor's room grid under a full-width Sample Hotel SVG. "All floors →" link on Chief / Area / Duty / Service / Maintenance homes.

### App Owner — the founder's own account (founder request, 2026-12-26)
The founder asked for an "owner account" and then made clear it means the owner of the app, not of the hotel. The Hotel Owner sample (Gina) built first was a misreading and is gone; it is in git history up to `8a665de`.

The build pack names no position for the person who runs the app, so apart from what it does say (cited below) this is an assumption awaiting the founder's comments. `App Owner` is first in the sign-in list, with no real name.

- **Hotel** is the pack's "Edit" (BUILDING.md, T22): name, floors that open first, last day of each step. Saved on that phone only, counted from the phone's real date, in no file. It also restores the sample: records only, or records, hotel and people.
- **People** adds a person, changes a position or team, closes and reopens an account. Per master prompt section 7: nobody changes their own position, every change is recorded, a closed account stops at once, no password is ever set or seen. Closing says how many open tasks are left behind, and the home keeps showing them. The last Chief Engineer cannot be closed or moved. The pack lets a Chief Engineer create everyone below but does not say who creates the Chief Engineer; here it is the App Owner.
- **View as** opens any position's screens, with a bar at the top to come back. A move made this way is recorded under the sample person and marked "(App Owner)".
- **Comments** lists every saved comment, opens the screen it was written on, and sends them all.
- **Changes** is the record of every account and settings change. It survives a restore.
- **App** shows the version and what is new, and checks for an update.
- **No engineering approval and no hotel records.** As itself, the account can only report a problem and follow it. `sees()` and `can()` refuse the rest.

**Decisions stay private (founder decision, 2026-12-26).** They remain between the sender and the Chief Engineer. "View as" can show the sample ones, as the Position screen always could. A real build must not carry "View as" over to a real hotel's records without the hotel's agreement and FSIS-0804; that is undecided.

People must stay sample names until slice 4. The pack allows only the hotel's name, floors and dates to be real, and only on the phone.

Not built, because it needs a server: the invitation link, and refusing a closed account on another device.

Fixed at the same time, for every position:
- A person could approve a purchase or decision they had asked for themselves.
- "Can wait" could be switched by positions that have no say over the item.
- Record cards showed "On time" for late and blocking items.
- A refused critical permit did not count as a blocker.
- Back from a card opened on a home led to an empty folder.
- The Summary counted every room in the hotel instead of the rooms in the chosen step.
- Supervisors could not open the files and posts of their own department, and saw the other department's posts.
- A file added by hand had a blank row and landed in no department. A post added by hand ignored its start date.
- Files, Team and People lists were cut short before sorting, so a new item could be missing.
- A punchlist could be opened by its address without access to the room.

Still open:
- The "+" tiles do not check the position.
- T04 (40 words or fewer on a home) fails on the five homes with the full building, at 52 to 58 words, and just fails on the Plant Supervisor's at 41. The drawing alone has 23, from the roof plant and floor labels added on request. The App Owner's home has 24 to 26.

## Blocked

### Slice 4 — real records, real people
`BLOCKED_WITH_EVIDENCE`. Per the master prompt table: needs *slice 3 passed, and written permission from the hotel's owner*. Written permission has not been issued. Master prompt §9 also forbids a real hotel name, dates, photo, logo, drawings, contracts, permits, or the names of its staff and contractors in this repository, so until the owner's written release is on file, the pack stays on the sample dataset in `src/seed.js`.
Required to unblock:
- Written permission from the hotel's owner naming this prototype and this repository.
- FSIS-0804 client-data gate mapped and tested (cross-tenant deny, server/API/RLS+GRANT tests, protected backup restoration).
- FSIS-0805 session/account tests for the real sign-in that replaces slice 3's sample gate.
- FLIS-0602 commercial-release legal gate if the prototype is used to onboard a paying client.

### Slice 6 — real hotel photo
`BLOCKED_WITH_EVIDENCE`. The "all floors" view is live as a placeholder footprint; the master-prompt "hotel photo" part is blocked by §9 (no real hotel photo in this repository). The current SVG stays generic until the founder approves a specific, cleared image.

## Release gates that apply to any real-site deployment, regardless of slice

- `FSIS-0803` agent-generated application security verification.
- `FSIS-0804` client data breach prevention and recovery release gate.
- `FSIS-0805` JWT and session revocation gate.
- `FLIS-0602` commercial/privacy/paid-client legal release gate.
- `FPJIS-CORE-3508` and `FPJIS-CORE-3506` critical-patch and continuity gates.

This prototype is explicitly out of scope for all of them — it is a sample-only slice package. Do not ship it to a live site.
