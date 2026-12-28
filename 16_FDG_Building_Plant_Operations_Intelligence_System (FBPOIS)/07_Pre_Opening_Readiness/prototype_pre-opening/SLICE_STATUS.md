# FBPOIS pre-opening prototype — slice status

## Stage 7 of the update, 2026-12-27: per-room construction stage, snap focus scroll, show-all chip

Done in this stage:

- **Every room carries its own `constructionStage`.** The baseline is seeded from the floor's intended stage (`PROPERTY.floorStages[floor]`) at seed time, then the per-room field owns the reading. Not-built floors seed their rooms at `0` (Services in); the compute reads that straight off the records. The sticky Services-in-seed workaround that stage 5/6 needed is gone — `stageOf` now goes `floorBuilt` → `stageFromRecords`, and the old `floorStages` map is only a cold-start fallback.
- **`stageFromRecords` is a lot shorter.** The per-room rule collapsed to: Released → Clean (4); open snag or Repair In Progress → `min(construction, 2)`; otherwise → `room.constructionStage`. Punchlist state doesn't move the construction reading — that's inspection progress, not where the walls, services and fittings are. The floor compute is still the majority rule.
- **Show-all chip in the floors headline.** A pill-style button next to the "X / Y rooms released" line toggles between focus-first (one floor expanded, stage 6 default) and show-all (every floor's grid open, the stage 5 whole-tower view). The chip's `aria-pressed` tracks state; the label flips between "Show all" and "One floor".
- **Focus scroll is a snap, flushed by render().** Taps set a pending-floor latch; `render()` flushes it at the very end, so the scroll lands on the same frame as the newly-painted DOM. `scrollIntoView` now uses `behavior: 'auto'`, which does not queue overlapping smooth animations when the user taps several floors in a row. `requestAnimationFrame` is out — it gets throttled on a backgrounded tab, which made automated tests and parked phones drop scrolls silently.

Checked with `verify/stage7_test.py` in desktop Chromium (40/40 pass). Stages 2-6 regression suites still pass (17 + 18 + 10 + 13 + 31 = 89/89). Stage 1 is a pre-SHOW_USERS=false legacy suite and was not re-plumbed.

Not done, carried into stage 8:
- The construction-stage baseline lives in `PROPERTY.floorStages`, which is still founder-set. A real build would edit a floor's rooms directly (e.g. "floor 12's rooms are at Closed up now") and the floor reading would follow. A small screen that lets the owner move a floor's rooms forward by one stage would close this loop.
- The show-all view scrolls the page, not an internal container. On a phone, keeping the floors drawing pinned to the top while the grids scroll below would read better.
- The chip is only on the floors screen. The same toggle could live in the home's building SVG — tap the drawing to open the focused floor's grid without a route change.

---

## Stage 6 of the update, 2026-12-27: built-flag, seeded punchlists, focus-first floors

Done in this stage:

- **A per-floor "physically built" flag replaces the sticky -1.** `PROPERTY.floorsBuilt` is now the source of truth for whether a floor exists yet; `PROPERTY.floorBuilt(floor)` is the gate. `PROPERTY.stageOf(floor)` first checks `floorBuilt`; when false, returns -1 regardless of records. Services in (seed 0) stays sticky until the compute clearly shows the floor has climbed past Closed up. Floors 17–19 are still Not built; flip them to `true` in the map once their walls are up and the records will take over.
- **Seeded punchlists on floors 8-10 exercise stages 2 and 3 of the per-room rule.** Floor 8 gets 10 Complete punchlists on its un-released rooms; floor 9 gets 5 Complete + 10 In-progress; floor 10 gets 13 In-progress. The sample now tells a real construction story: 5-7 Clean, 8 Fittings, 9-10 Finishes, 11-13 Closed up, 14-16 Services in, 17-19 Not built.
- **`punchStateForRoom` reads punchlist records too.** A room with a Complete punchlist draws as Verify (blue) on the Punchlist view; a room with an In-progress punchlist draws as Open (orange). The room's base state (Released / Ready / Repair) still wins where present, and Safety (open critical snag) still wins over everything.
- **The per-room stage compute agrees with the Punchlist view.** An open snag or a room in Repair In Progress drags the per-room stage down to Finishes (2), overriding an earlier Complete punchlist. Without the guard a room could count as Fittings (3) in Progress and show Safety (red) on Punchlist for the same tap — one picture said "nearly released", the other said "stop". Now one room only ever votes for one stage.
- **Focus-first floors screen.** `floors()` expands one floor's grid at a time; every other floor is a one-line collapsed header that shows the stage label ("Floor 14 — 0/25 released · Services in"). Tapping a collapsed header switches focus. Tapping a floor number on the solo home sets focus first, then opens the floors screen, so the right section is already open when the screen paints.

Checked with `verify/stage6_test.py` in desktop Chromium (31/31 pass). Stages 2-5 regression suites still pass (17 + 18 + 10 + 13). Stage 1 is a pre-SHOW_USERS=false legacy suite and was not fully re-plumbed here.

All three "carried into stage 7" items landed in stage 7 above.

---

## Stage 5 of the update, 2026-12-27: majority stage rule, Not-built sticky, tap-a-floor focus

Done in this stage:

- **Stage-from-records is no longer a release-% heuristic.** `PROPERTY.stageFromRecords(floor)` now derives a per-room stage from state + punchlist completeness + open snags (Released → 4, Complete punchlist → 3, Ready for Inspection → 3, Repair In Progress → 2, Open snag → 2, In-progress punchlist → 2, Inspection Required → 1), then aggregates to the floor with the majority rule: the highest stage reached by more than half the rooms. On the sample, floors 5–7 are Clean because the released majority sits at stage 4; floor 8 drops to Closed up (10/25 released is not a majority); floors 9–16 land at Closed up because every room is at Inspection Required.
- **"Not built" is sticky.** `PROPERTY.stageOf(floor)` keeps the seed's `-1` when the records would only compute `1` (Closed up). The schedule leads until the records contradict it strongly. Floors 17–19 still read as Not built; if every room there moved to Released or Ready for Inspection, the compute would override.
- **Tap a floor number to focus it.** The floor label on the solo home is now a tappable `<g data-floor-goto="N">` (with a transparent hit rect for a thumb-friendly target). A tap routes to `#!floors/app-owner` and scrolls the matching `<section id="floor-N">` into view; the floors screen already draws the per-floor room grid, so this gives Francis the per-floor focus he asked for without a new screen.
- **Stage-4 taps still work.** Punchlist rooms and public-area rects still open their place card on tap.

Checked with `verify/stage5_test.py` in desktop Chromium. Stages 1–4 still pass.

Not done, carried into stage 6:
- The stage compute still conflates "the floor exists" with "the floor has room records". A per-floor "physically built" flag would let the compute override the seed cleanly on floors 17–19 once they really come online.
- Punchlist Complete / In progress punchlist records are read, but the sample seeds none of them. Seeding a realistic punchlist set would exercise stages 2 and 3 of the per-room stage rule end to end.
- Floors screen scrolls to the tapped section but has no "focus mode" UI — just a scroll. A collapsed-by-default list with the tapped section expanded would read faster.

---

## Stage 4 of the update, 2026-12-27: honest Progress, stage from records, tap-to-open rooms

Done in this stage:

- **Progress rows read as one colour.** The lit-over-stage overlay for released rooms is gone. Every room on a built floor draws in the floor's stage colour; the "released / total" count on the right carries the release signal now. A floor with half the rooms released no longer shows two shades on the same row.
- **Floor stage is computed from room records** where there is enough signal to compute it. `PROPERTY.stageFromRecords(floor)` reads `DB.of('room')` for that floor and returns a stage index when at least one room has moved past "Inspection Required". The rule maps release percentage to stage: `≥80% released → Clean`, `50–80% → Fittings`, `25–50% → Finishes`, `>0% → Closed up`. Floors where no room is past "Inspection Required" but at least one is "Ready for Inspection" still land at Finishes; the rest at Closed up. `PROPERTY.stageOf(floor)` prefers the compute; the seed map stays as the baseline for the untouched top of the tower. On the sample, floors 5-9 now read from records and floors 10-19 still read from the seed. The compute is more conservative than the earlier seed on floors 5 and 8-10, because the records say so.
- **Rooms are tappable on the Punchlist view.** Each room rect is wrapped in `<g data-room="room-NNN">`; a tap routes to `#!place/room-NNN/app-owner/rooms`, which opens the room's place card with its punchlist and open snags. Public-area rects on Punchlist are tappable the same way. Progress view stays passive — rooms there are read-only.
- **The old sign-in flow is unchanged.** SHOW_USERS=true position homes still see `fullBuilding`, with its cells intact.

Checked with `verify/stage4_test.py` in desktop Chromium. Stages 1–3 still pass.

Not done, carried into stage 5:
- The release-percentage rule is a heuristic. A real build will drive construction stage from punchlist completion, inspection records and move history, not from released percentage alone. The seed map stays as a fallback only.
- The Punchlist view shows the whole building at once. Francis may want a focus mode that zooms to one floor.
- Rooms with no record (none exist in the sample, but a future build could prune them) show as whatever `stageOf(floor)` says. A per-room "stage" field would give the Progress view room-level granularity.

---

## Stage 3 of the update, 2026-12-27: trimmed building, Progress vs Punchlist, five construction stages

Done in this stage:

- **Solo building is trimmed.** The Cooling strip, the lift shaft, the Power/Water/Fire basement cells and the Permits/Team/Handover right-side slips are gone from the drawing — they live in the nine-cell grid underneath (file 2 §2). What stays: the roof-deck plant row with its "+", 15 guest-floor rows with per-floor count on the right, podium (L4, L3, GF) with its "+" affordance, and a public-area band. The new drawing is `BUILDING.soloBuilding({step, view})`; `BUILDING.fullBuilding` is unchanged so the SHOW_USERS=true position homes still see their picture (U19).
- **Progress vs Punchlist is a real switch now, not a navigation stub.** One tap on the home flips `data-view` on `.home-solo` and re-renders without touching the hash. A module-level `soloView` holds the state; `window.SCREENS.setSoloView` calls `window.APP.render`. The switch doesn't move the user off the home, so the Back button never fights the toggle (U15).
- **Progress view** colours each floor by its construction stage, out of five: Services in, Closed up, Finishes, Fittings, Clean, plus "Not built" for floors still bare. Colours come from file 2 §4: `#2C171B · #5A3036 · #8A7A76 · #8CC4E8 · #F0A63A · #FFE9BF` (U17). Per-floor count on the right reads "released / total" (sample 5-6 are Clean and almost ready; 19 is still Not built).
- **Punchlist view** colours each room by its state: `Not built #2C171B`, `Inspect #8A7A76`, `Open #F0A63A`, `Verify #8CC4E8`, `Clear #FFE9BF`, and `Safety #FF4B4B with a white outline`. Safety is a stop sign per room; it never draws as a bare red dot (file 2 §4; U18). Mapping from existing room state: Released → Clear; Ready for Inspection → Verify; Repair In Progress → Open; otherwise Inspect. A room with an open critical snag always wins Safety, whatever the state field says.
- **Five construction stages** are published as `window.STAGES`. The six-state punchlist palette is `window.PUNCH_STATES`. `PROPERTY.floorStages` maps each floor to a stage index; `PROPERTY.stageOf(floor)` is the lookup. The 2-step date model stays in `PROPERTY.steps` and still drives the date tiles and the gate calculations — construction stages are a separate per-floor axis, not a replacement (U20).
- **Legend changes with the view.** Progress shows the six stage swatches; Punchlist shows the six punchlist swatches with the white stop sign for Safety.

Checked with `verify/stage3_test.py` in desktop Chromium. Stage-1 and stage-2 tests still pass. The nine-cell grid still reaches every build-5 scope (stage-2 U10). No literal from the forbidden green/teal list is in the source (U11).

Not done, carried into stage 4:
- Tapping a room on the Punchlist view should open its record or its punchlist. Today it is read-only.
- The Progress view's released-room tint (lit) sits on top of the stage colour; a floor that has some released and some unreleased rooms shows two shades on one row. Francis may want the whole row to read as one stage with the released rooms marked some other way.
- The construction stage per floor is still founder-set in `PROPERTY.floorStages`. A real build needs that stage to come from records (punchlist completion, inspections), not from a seed map.

---

## Stage 2 of the update, 2026-12-27: solo home, three sections, red theme

Done in this stage:

- **SHOW_USERS is off by default.** The sign-in and position screens never show; `u-owner` is signed in as soon as the app boots, and any address like `#!login`, `#!position` or `#!building` is rewritten to the one home at `#!home/app-owner`. Setting `window.SHOW_USERS = true` in the console puts the build-5 sign-in and position flow back, so T04 and the position tests still pass (U08).
- **One solo home for the owner.** Bold FDG mark, hotel name and Sample chip at the top. Two date tiles for "2 floors" and "Soft opening". A Progress/Punchlist switch. Below, the building drawing. Below that, nine cells: Power, Water, Fire, Lifts, Cooling, Permits, Team, Handover, More. A bottom bar with three tabs: Pre-opening (active), Operations (Next), Maintenance (Last). Operations and Maintenance have no click handler and no pointer cursor — they are labels, not buttons (U09). Pressing Punchlist opens the Problems folder; stage 3 will replace that with the punchlist overlay on the building.
- **Nine cells reach the earlier scopes.** Permits → Permits. Team → People. Handover → Chief's one-page Summary. Power/Water/Fire/Lifts/Cooling all land in Plant. More opens a list of Rooms, Snags, Tests, Problems, Summary, Buying, Files, Comments, Changes, Hotel and App — every scope the old build 5 owner home had (U10).
- **Red palette.** `:root` publishes the new tokens — `--red`, `--on-red`, `--night`, `--wine`, `--line`, `--paper`, `--ink`, `--ink2`, `--lit`. The old names (`--lime`, `--dusk`, `--dark-pane`, `--mute`) alias the new ones so the build-5 class rules keep working without a sweep. `styles.css` and `src/building.js` carry no literal from the forbidden list (U11); the hover `rgba(174,246,143,...)` and `rgba(7,21,26,...)` leftovers are gone.
- **Danger is a white stop sign, not a bare red dot.** `.stop` is a red circle with a white border and a white "×" inside. The legend row carries one; stage 3 will push it into the places that call for it today (U12).
- **Viewports.** No horizontal scroll at 360×800, 390×844, 820×1180 or 1440×900 (U13). Chrome words on the home, excluding the inline building SVG, come to 38 (U14 ≤ 40).

Not done, carried into stage 3:

- The Progress and Punchlist views of the building: today both show the same drawing. Progress only needs the per-floor colour; Punchlist needs the per-place safety / open / verify / inspect / clear markers.
- The building SVG still carries Permits, Team, Handover, Power, Water, Fire and Cooling cells drawn next to the floors. File 2 §2 says to remove them from the SVG once the nine-cell grid covers them. The grid is up, but the SVG has not been trimmed; the picture is louder than target-screens-red.png.
- The five-step construction progress is in `window.PROPERTY.steps` as two steps (first floors, soft opening). The five listed in the founder decisions (Services in, Closed up, Finishes, Fittings, Clean) are a stage-3 schema change.

Checked with `verify/stage2_test.py` in desktop Chromium. The stage-1 tests still pass.

---

## Stage 1 of the update, 2026-12-27: safe records and MEPF punchlists

**Founder decisions, 2026-12-27.** (1) Users are hidden for now: one person sees and does everything; the user code stays. (2) The app has three sections, built in this order: Pre-opening (construction progress and punchlisting), Operations, Maintenance. (3) The theme changes from green to red. The interactive building stays. (4) The five construction steps are accepted: Services in, Closed up, Finishes, Fittings, Clean. (5) The punchlist gets MEPF functional checks. (6) The founder states that he owns the hotel and will use the prototype there before any launch or sale. That answers the owner-permission block of slice 4 for his own phone. Source: Claude chat.

Done in this stage:

- **Records** are in IndexedDB, one row each, photos as files. "Saved" messages appear only after the phone has stored the change; a failed save is announced and taken back, and the report form keeps what was typed.
- **Dates** entered by a person are real days and become late. The sample keeps relative days.
- **Build 5 data** is copied over once: records, settings, account, photos. Its old copy stays in `localStorage`, without photos from the second start.
- **No photo step passes without a photo.**
- **MEPF functional punchlists** for guest rooms (46 checks), public areas, pumps and tanks, heat pumps, generators and panels, the fire pump and lifts, grouped by trade. Wording shortened from the pre-punchlist library; each check keeps its PPC reference. No limits are set. Which failed checks start as critical is an engineering proposal for the founder to review.
- **Owner account** sees every record and can make every move. Snags take two moves: Fixed (trade and photo after), then Verify. A move that needs a second person under the full rules is marked "same person".
- **Start with my hotel** removes the sample and keeps the building, tests and permits, all unstarted.

Not done: hiding sign-in and the three sections, red theme (stage 2), construction steps (stage 3), the rest of the punchlist work (stage 4), backup. **There is no backup.** A lost phone is lost data until the Android app can save a file.

Checked with `verify/stage1_test.py` in desktop Chromium. Real hotel names, dates and photos stay on the phone and never go into this public repository.

---

As of 2026-12-26. Source of record: `src/*.js`, `index.html`, `styles.css` in this folder.

## Done

### Slice 1 — the headline screens + T06 flow
Building → Position → per-position Home → Folders → Record card → Report FAB. Hash router, localStorage store, moves table, 10 opening-gate calc, SVG building drawing. All 10 sample gate counts match 02§6.

### Slice 2 — tests, rooms, permits, decisions move; can-wait; windows light
Per-record Needs panel (photo, days, text, one-of, tech-of-dept, system), can-wait toggle for test/room/area/post/file/purchase, Rooms colour-light on the Chief's building SVG when released.

### Slice 3 — sample sign-in gate
`#!login` lists the 11 sample people grouped by position. Tap → `DB.signIn(id)` → home. Sign out on every home header → `DB.signOut()` → login. Persists a `signedIn` flag on the phone.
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
- Superseded 2026-12-27: the account now sees every record and can make every move.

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
