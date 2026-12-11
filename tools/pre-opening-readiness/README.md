# Pre-Opening Readiness tool (FBPOIS POR)

Checks and reports on a POR project package (CSV registers) per
[FBPOIS-POR-0001](../../16_FDG_Building_Plant_Operations_Intelligence_System%20(FBPOIS)/07_Pre_Opening_Readiness/FBPOIS-POR-0001%20-%20Readiness%20Register%20Data%20Standard.md).

```bash
python3 tools/pre-opening-readiness/por_tool.py validate  <package> [--report QA_Report.md]
python3 tools/pre-opening-readiness/por_tool.py dashboard <package> [--out Dashboard.md] [--as-of YYYY-MM-DD]
python3 tools/pre-opening-readiness/por_tool.py workbook  <package> <out.xlsx>   # needs openpyxl
python3 tools/pre-opening-readiness/por_tool.py kit       <package> <out.xlsx>   # printable contractor pre-punchlist kit
python3 tools/pre-opening-readiness/por_tool.py app       <package> <out.html>   # offline single-file checklist/punchlist app
python3 tools/pre-opening-readiness/por_tool.py app       <package> <out.html> --rooms <inventory.csv|xlsx>   # with the real rooms
python3 tools/pre-opening-readiness/por_tool.py rooms     <package> <inventory> [--rows DIR]   # check room list, IG-002 facts, draft rows
python3 -m pytest tools/pre-opening-readiness -q                              # LibreOffice optional (formula recalculation test)
```

Google Sheets sync (`google_sheets_sync.gs`, deployed by the sheet owner as an Apps Script web app):

```bash
node tools/pre-opening-readiness/gas_sync_selftest.js                       # script logic against in-memory Google stand-ins
node tools/pre-opening-readiness/gas_mock_server.js [port]                   # the real script behind Google's 302-redirect pattern
python3 tools/pre-opening-readiness/gas_live_test.py --config <file outside the repo>   # 13 checks against a real deployment
```

`gas_live_test.py` has five safeguards:
- It runs only when every area and punch item in the endpoint's latest backup is live-test or sample data. It looks at the content, not a marker.
- It never prints the key.
- It shortens the URL, including Workspace domains.
- It refuses a config file inside the repository, and a URL that does not start with https://.
- It reads config files written with a BOM.

Its 13 checks cover the web app's answers. Confirm the tab contents and the Drive folder in Google. `test_gas_live.py` proves the harness against the mock server. The harness passed 13/13 against a real deployment on 2026-12-01; see the sync guide.

The tool reads registers and never edits them. `workbook` and `kit` refuse to run if validation fails. The kit has one checklist sheet per area type with Pass/Fail/N/A dropdowns, hold points highlighted, and a live "ready to request inspection" flag (0 fails, 0 blanks, 0 open hold points).

## Another project, and field data back into the logs (2026-12-05, FBPOIS-GAP-0001 P5/P6)

- `python por_tool.py init <new-folder> --from <existing-package> --code HX --name "Harbour Test"` scaffolds another hotel's package: header-only registers, the generic checklist library (Grand Summit MRR links blanked) and `por_project.json` with its code and name. IDs, the app, the kit and the dashboard then use that code and name. Grand Summit is unchanged.
- The checker now also enforces: Release register status is a controlled list and C5 Authorized needs C1–C4 Satisfied; every register with a status and an evidence column needs evidence for Accepted / For Acceptance / Not Applicable; a post-opening deficiency needs the residual-defect decision (MD-009); a specialist register Accepted while its MRR item is not raises a warning.
- `python por_tool.py import <package> <backup.json> --out <folder outside the repository>` turns a pre-punchlist app backup into `Self_Inspection_Log.draft.csv` and `Punchlist_Log.draft.csv`, the photo files and `import_notes.md`. Drafts only: self-inspections are Draft, no RFPI rows (the app records no submission), blanks the phone cannot know (rfpi_ref, raised_by, dates) stay blank, and the notes list what the checker would report if the rows were appended as they are. It refuses an output folder inside the package or the repository, because field data names people and carries photos. The package is never edited.
- Tests: `python -m pytest tools/pre-opening-readiness -q` gives 90 passed, 3 skipped (2026-12-05). Independent review is still pending.
