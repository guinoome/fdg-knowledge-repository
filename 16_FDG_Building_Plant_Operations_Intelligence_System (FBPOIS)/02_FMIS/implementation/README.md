# FMIS Local Implementation Prototype

This folder contains a first local FMIS implementation slice aligned to the FMIS architecture package.

## What is included
- A SQLite-backed FMIS service with local authentication, plant/equipment management, status history, work orders, and PM plans.
- A simple Tkinter desktop UI for the initial Chief Engineer dashboard view.
- Regression tests covering authentication, equipment status history, and work-order/PM lifecycle behavior.

## Run locally
From this directory:

```powershell
python app.py
```

## Dependencies

Python 3.14 with the standard library, plus:

- `openpyxl` — Excel export
- `reportlab` — PDF export

Both are required for the reporting formats FMIS-AGENT-ENGINEERING-INSTRUCTIONS §27
asks for. Install once:

```powershell
python -m pip install openpyxl reportlab
```

Neither is used for anything except writing export files, and neither needs network
access once installed. The application itself stays fully local.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)_Master_Index|16 FDG Building Plant Operations Intelligence System (FBPOIS) Master Index]] → this document

### Reconciliation note — 2026-12-05 (Issue #11 I11-F04 / I11-F10)

The export, backup and audit code that this README and the FMIS evidence register describe (`fmis/exporters.py`, `fmis/backup.py`, `tests/test_fmis_audit.py`, `tests/test_fmis_backup.py`, `tests/test_fmis_exports.py`) is **not on main**. It exists only on the local, never-pushed branch `fbpois/local-completion` (tip `9f0b780`, 2026-08-23), classified LOCAL_ONLY_BRANCH / NOT_ON_MAIN. On main, the export dependencies and export/backup claims above do not apply. On 2026-12-05, `python -m unittest discover -s tests` passed 16/16 (10 core + 6 UI) on a copy of main f0d09f7. In that suite, `tests/test_fmis_core.py:106` closes a work order with `update_work_order_status(work_order_id, "Closed")` and no actor (I11-F02, still open). Whether to port the code is founder decision D1 in [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/06_Incremental_Release_and_Patch_Governance/FBPOIS-GAP-0001 - Open Items and Decision Register|FBPOIS-GAP-0001]] §1; the file list is in §3.
