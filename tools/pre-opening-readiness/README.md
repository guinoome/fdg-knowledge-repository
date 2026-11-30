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

`gas_live_test.py` refuses to run against an endpoint whose latest backup holds real inspection data, never prints the key, and refuses a config file inside the repository. `test_gas_live.py` proves it against the mock server.

The tool reads registers and never edits them. `workbook` and `kit` refuse to run if validation fails. The kit has one checklist sheet per area type with Pass/Fail/N/A dropdowns, hold points highlighted, and a live "ready to request inspection" flag (0 fails, 0 blanks, 0 open hold points).
