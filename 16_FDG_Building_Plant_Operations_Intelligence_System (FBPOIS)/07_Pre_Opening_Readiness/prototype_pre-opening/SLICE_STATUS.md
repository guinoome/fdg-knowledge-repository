# FBPOIS pre-opening prototype — slice status

As of 2026-12-26. Source of record: `src/*.js`, `index.html`, `styles.css` in this folder.

## Done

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

### Hotel Owner — sample account (founder request, 2026-12-26)
Sample person Gina, first in the sign-in list. The build pack has no owner position, so everything below is an assumption awaiting the founder's comments, except where a founder decision is noted:
- **Looks, never changes.** No move, "Can wait", "+", punchlist or shared-step change is allowed (`ACCESS.readOnly`). The owner can still report a problem, like everyone else.
- **Sees** rooms, areas, permits, purchases, every blocker and late item, and what they reported. Everything else answers "No access".
- **Does not see decisions.** The pack keeps a decision between its sender and the Chief Engineer (02 section 1). **Founder decision, 2026-12-26: keep them private.**
- **Home:** days and blockers for each opening step, then Problems, Permits, Purchasing and Summary, then the three worst problems, then the building.
- **Each card says** when, what it holds up and who has it. "Who" is the named person, or the positions that can make the next move in the moves table.
- **No approval rights.** Whether the owner approves some purchases is open with the founder.
- **Purchase cost** is shown as recorded, with no currency and no total: the form asks for the cost of one unit, but the sample records do not say whether theirs is per unit or for the lot.

Fixed at the same time, for every position:
- A person could approve a purchase or decision they had asked for themselves.
- "Can wait" could be switched by positions that have no say over the item.
- Record cards showed "On time" for late and blocking items.
- A refused critical permit did not count as a blocker.
- Back from a card opened on a home led to an empty folder.
- The Summary counted every room in the hotel instead of the rooms in the chosen step.

Still open:
- The "+" tiles and the punchlist buttons are blocked for the owner but do not check the other positions.
- T04 (40 words or fewer on a home) fails on the six homes with the full building, at 50 to 57 words. The drawing alone has 23, from the roof plant and floor labels added on request.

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
