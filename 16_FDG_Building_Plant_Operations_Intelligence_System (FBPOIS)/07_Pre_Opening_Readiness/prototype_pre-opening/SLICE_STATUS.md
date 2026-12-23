# FBPOIS pre-opening prototype — slice status

As of 2026-12-24. Source of record: `src/*.js`, `index.html`, `styles.css` in this folder.

## Done

### Slice 1 — the headline screens + T06 flow
Building → Position → per-position Home → Folders → Record card → Report FAB. Hash router, localStorage store, moves table, 10 opening-gate calc, SVG building drawing. All 10 sample gate counts match 02§6.

### Slice 2 — tests, rooms, permits, decisions move; can-wait; windows light
Per-record Needs panel (photo, days, text, one-of, tech-of-dept, system), can-wait toggle for test/room/area/post/file/purchase, Rooms colour-light on the Chief's building SVG when released.

### Slice 3 — sample sign-in gate
`#!login` lists the 10 sample people grouped by position. Tap → `DB.signIn(id)` → home. Sign out on every home header → `DB.signOut()` → login. Persists a `signedIn` flag in localStorage.
This is a UI prototype gate, not real auth.

### Slice 5 — rest of Admin, one-page Summary, turnover, plant log, readings
Admin folders: Permits, Purchasing, People, Memos, Files, each with its Add FAB. Chief's Summary one-pager (days, rooms, blockers, late, permits waiting, decisions out, 10-gate dotted list). Duty Turnover folder with derived rows. Plant Supervisor's Plant and Readings folders from the machine/meter lists.

### Slice 6 (partial) — all floors detail view
`#!floors/<position>` on the five roles that see the full building. Shows every floor's room grid under a full-width Sample Hotel SVG. "All floors →" link on Chief / Area / Duty / Service / Maintenance homes.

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
