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

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- The seeded accounts and default password in `fmis/services.py` are for synthetic local data only. Replace them, and the unsalted SHA-256 password hashing, before any real or networked use (R1, R3; [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]]).
