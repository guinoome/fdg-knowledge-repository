# Grand Summit — Handover (Rev 2, 2026-12-01)

**Rev 2.11 update (2026-12-07):** FBPOIS-GAP-0001 code packages **P5 and P6** landed on this branch at commit `8646a7e`, so PR #33 now carries them along with the Grand Summit work.
- **P5** (POR tool reuse and checks): a per-package config + `init` scaffold lets `por_tool.py` run against a project other than Grand Summit. Package name, folder and property name are resolved from `pre_opening_readiness.toml`. New `por_tool.py init <name>` creates a blank package with the right folder shape and a sample config. Existing CSV registers and the checker rules in POR-0001 are unchanged.
- **P6** (POR field-data import): `por_tool.py import <backup>` turns the pre-punchlist app's `.fdgbak` into draft SIR / RFPI / punch rows. The command writes outside the repo by default (`--out` required; `--allow-repo` for the test fixtures only), so field data stays out of the public repository until MD-012 is decided.
- Tests: 90 passed, 3 skipped. Grand Summit still PASSes `por_tool.py validate` (0 errors, 0 warnings).
- Scope: these packages do not change Grand Summit's own registers, dashboard, workbook or pre-punchlist app.

**Rev 2.9 update (2026-12-01): live Google sync verified; review findings fixed.**

**Live Google test.** On a TEST sheet in the owner's Google account the web app passed 13/13. The tabs read back through the Google Sheets API were formula-safe and had no extra tab. The real app synced from a browser, and Restore brought the data back with its photo. Evidence: [Live_Sync_Test_Evidence_2026-12-01.json](Live_Sync_Test_Evidence_2026-12-01.json).

**Review findings.** An independent review of commit 2e7d104 confirmed 21 findings: 4 important, the rest minor, some duplicates. All are fixed and covered by tests:
- Phones that used the preview no longer give real room types its invented "no connecting door" N/A lines.
- A newer room list now moves existing rooms to its floor and room type, and a restore re-applies the list.
- The live-test guard decides by content, not by a marker, and the app will not restore a live-test copy.
- The script compares the key with stray spaces trimmed, and the key has 96 random bits.
- The brief's no-deferral statement is now true. The checker and the app allow no deferral until MD-009 is decided.
- Room lists: clear errors for unreadable files, Excel's Windows CSV is read, the real row number is shown, leading zeros are kept from '0000' cells, and the checks add ID collisions, a room connecting to itself, and one name per room type.

Version 2 of the script was redeployed and passed 13/13 on Google, under the same URL. Tests: 79 passed, 3 skipped.

**The TEST sheet and its deployment are still live**, and the test key was handled in this session. Archive the deployment, or run `newSyncKey` again, when they are no longer needed.

**Rev 2.8 update (2026-12-01, local desktop session):** the four open items are now ready to close. The remaining steps belong to people, not code.

| Open item | State now | What closes it |
|---|---|---|
| MD-013 entry criteria + A/B/C categories | [Decision brief](../00_Project-Control/Management_Decision_Brief_MD-013_IG-035.md) with recommendation (adopt), interim no-deferral rule until MD-007/MD-009, sign-off block | Management signs; record in the Decision Log; issue kit to Main Contractor |
| IG-035 heat pump arrangement | Same brief: REQ-053 information request ready to send, boundary at the outlet isolation valve proposed | Management directs and sets the due date; records arrive and are logged as SRC rows |
| IG-002 room list | [Request + template](../05_Guestrooms-and-Facilities/Room_Inventory_Request.md); `por_tool.py rooms` checks it and drafts `GS-AREA-` / `GS-RM-` rows; `app --rooms` loads the real rooms (no sample data; phones keep their work) | Project Management sends the approved inventory. Keep it outside the public repo until MD-012 |
| Live Google Sheets sync | **Done 2026-12-01 (Rev 2.9):** 13/13 on a real TEST deployment (versions 1 and 2), tabs checked, app sync and restore against Google | Owner repeats steps 1–5 of the [guide](../03_Construction-and-Turnover/Pre-Punchlist/App/Backup_and_Google_Sheets_Sync_Guide.md) on the production sheet |

A search of the workstation's local folders found no Grand Summit room list or heat pump schedule. It turned up only unrelated files and a generic heat pump user manual with no model identified, so nothing was logged as a source. Tests: 67 passed, 3 skipped (LibreOffice and Python Playwright not installed on this PC).

**Rev 2.7 update:** data-loss protection in the app ([guide](../03_Construction-and-Turnover/Pre-Punchlist/App/Backup_and_Google_Sheets_Sync_Guide.md)): automatic device copies (last 20, restorable), backup file with photos, one-tap .xlsx spreadsheet (Areas, Results, Punchlist, Remarks, RoomTypes), and Google Sheets sync through the owner's own Apps Script (`tools/pre-opening-readiness/google_sheets_sync.gs`: sheet tabs, full backups and photos to Drive, offline queue, restore). Script logic self-tested against mocks; **live Google run still to be done by the owner**.

**Rev 2.6 update:** complete pre-opening dashboard: the app now opens on a *Pre-opening* tab built from every register (readiness by area, who to ask for which document, timeline windows and gates, phased release conditions, pending decisions, engineering/compliance/department status, site-inspection summary from the device, search across requirements, gaps, documents and decisions). Read-only and regenerated by `por_tool.py app`; current state shown honestly: 0 of 110 requirements accepted, 0 of 53 documents received.

**Rev 2.5 update:** guestroom checklist per room ([typical guestroom sheet](../03_Construction-and-Turnover/Pre-Punchlist/Samples/Guestroom_Typical_Checklist.md): GEN + GRM + GRB, 61 checks, 27 hold points) and one Overview dashboard in the app: every area as a tile by floor (not started / in progress / failures / ready), totals, room-type templates for typical N/A lines, add a run of rooms per floor, and the same failure in several rooms raised as one linked punch group. Floors L05/L06 and the four room types are samples until the room inventory arrives (IG-002). 42 tests pass.

**Rev 2.1 update:** heat pump room checklist `HPR` added (34 checks, 23 hold points; hot-water distribution beyond the outlet isolation valve excluded) plus an illustrative [sample punchlist](../03_Construction-and-Turnover/Pre-Punchlist/Samples/Heat_Pump_Room_Checklist_and_Sample_Punchlist.md). Library now 203 checks / 16 area types. Heat pumps are not in the brief: gap IG-035, request REQ-053.

**Rev 2 update:** contractor pre-punchlist kit [GS-POM-005-A](../03_Construction-and-Turnover/Pre-Punchlist/Pre_Punchlist_Procedure.md) added: 169 self-inspection checks over 15 area types (90 hold points), entry criteria E1–E10 the contractor must meet before requesting the initial punchlist, certificate / RFPI / document templates, three logs, printable Excel kit (`por_tool.py kit`). MRR now 110 items (GS-WS01-CON-013); decision MD-013 (adopt criteria and A/B/C categories) pending. Checker: 41 tests pass, 13 new for the pre-punchlist rules and the kit's live 'ready to request' flag (LibreOffice recalculation). Next for this kit: issue it to the Main Contractor for acknowledgement, management decides MD-013, and register areas as `GS-AREA-` rows when the room list arrives. Inspection dates to follow with the construction schedule.

**Rev 1 update:** [GS-POM-001 Rev 1 Master Plan](../00_Project-Control/GS-POM-001_Rev1_Pre-Opening_Master_Plan.md) issued; timeline now 50 linked activities with gates TL-118 / TL-157 / TL-160 (indicative windows, no critical path); engineering readiness and final handover checklists added; checker covers timeline logic (28 tests). Next action unchanged: collect the Critical records, then replace indicative windows with sourced dates and calculate the critical path.

## Working result

A maintained pre-opening control system for Grand Summit, under FBPOIS `07_Pre_Opening_Readiness`, separate from FWIS and FMIS:

- Mandatory baseline deliverables (brief §22F): Source Document Inventory + Source Audit Summary, Information Gap Register (34), Master Readiness Register (109 items, all 14 workstreams + program governance), Baseline Summary with management questions.
- Supporting registers: utilities (16), MEPF systems (44, system level), integrated tests (16), compliance (15), risks (12 candidates), decisions (12), package release conditions (20), departmental checklist (120), manpower/training (20), indicative timeline (6 windows); templates for turnover, guestroom acceptance, operational handover and post-opening deficiencies.
- Generated management dashboard (Markdown) and Excel workbook (dropdowns + live COUNTIF dashboard), both derived from the CSVs.
- Reusable FBPOIS standards: POR-0000 (architecture, boundaries, FWIS/FMIS handover) and POR-0001 (data standard enforced by the checker).

**Current counts (2026-12-05, from the QA report; the Rev 0 figures above are kept as history):**
- MRR 110 items and information gaps 35 (IG-035 added in Rev 2.1);
- information requests 53 and decisions 13 (REQ-053, MD-013);
- timeline 56 rows (6 windows + 50 activities);
- pre-punchlist library 203 checks;
- self-inspection, RFPI and punch logs: 0 rows each.

## Verification

- `por_tool.py validate` on this package: PASS, 0 errors, 0 warnings ([QA_Report.md](QA_Report.md)).
- `pytest tools/pre-opening-readiness`: **90 passed, 3 skipped** (2026-12-07, Rev 2.11; skips need LibreOffice or Python Playwright). Rev 2.11 added 11 tests for P5 (package resolution, `init` scaffold, per-package validate) and P6 (backup reader, draft row generation, `--allow-repo` guard, unit label validation). Rev 2.9 added regression tests for each confirmed review finding. Rev 2.8 added room-inventory checks (duplicates, codes, names, connecting rooms, xlsx numbers, register rows that validate) and the live-sync harness against the protocol server. The first run (24 tests, 2026-11-30) included 17 negative tests (duplicate ID, bad status, dangling links, Accepted without evidence/approver, unlabelled or non-ISO date, dependency cycle, missing workstream, resolved gap without evidence, risk rated before method, critical path without logic, package authorized without authority, R=V=A warning) and a LibreOffice recalculation test proving the workbook formulas equal the Python dashboard.
- All wikilinks and relative links in the new documents resolve.
- **Not verified:** any Grand Summit project fact. Only the brief was available.

## Limitations

- Every project status is Not Started (no work evidenced), Not Provided or To Be Confirmed. No dates, capacities, owners or risk ratings were invented, so the schedule (Stage 5) and a meaningful dashboard (Stage 6) wait for records.
- Timeline rows are the brief's indicative windows; no critical path is calculated.
- Regulatory rows name categories; FRCIM references are candidates until Compliance confirms applicability (IG-028).
- Accountability is by proposed role until people are named (IG-020, IG-021).
- Record confidentiality (MD-012 / IG-034): the repository is public; management should decide whether project-specific detail stays there.

## Next smallest valuable action

Collect the Critical items in the Information Request List (construction schedule, Pre-Operations Readiness Timeline, room inventory, MEPF design and equipment schedules, hot-water design, FLS/statutory status), log each as an SRC row, resolve the linked gaps, then re-run validate/dashboard/workbook. Management answers MD-001, MD-002, MD-006, MD-007 in parallel.

## P0 / governance receipt

| Item | Value |
|---|---|
| Source commit | main `f0d09f7` (fetched 2026-11-30); Rev 2.8 built on PR #33 branch `b325634` (fetched 2026-12-01); Rev 2.11 adds `8646a7e` (P5/P6) |
| Prior handover | None for Grand Summit or pre-opening (repository searched) |
| Reused | FRCIM-1504 catalogue, FBPOIS-ROLE-0004 boundaries, SDP-0003/0004 hierarchy and naming, FMIS-04, FWIS-SPEC-0007/0008/0009 as handover targets |
| Delta | New FBPOIS 07 branch, POR-0000/0001, Grand Summit instance, `tools/pre-opening-readiness`; Rev 2.11 adds per-package config / `init` scaffold (P5) and `por_tool.py import` for app field data (P6) |
| Unresolved source | All project records (IG-029) |
| UI scope | NO_UI_SCOPE (registers, documents, CLI tool; workbook is generated output) |
| Security | No secrets, credentials, payment or customer personal data; one personal name from the brief is kept only inside the unmodified original brief |
| Dispatch / independent review | Rev 2.9: 25-agent same-provider review workflow (finders + one skeptic per finding) on commit 2e7d104; 21 confirmed, all fixed. Cross-provider (Codex) review not run |
| Avoidable question repeated | No |
