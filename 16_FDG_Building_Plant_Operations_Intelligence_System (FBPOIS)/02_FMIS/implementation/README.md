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

## Sign-in and accounts (changed 2026-12-05, Issue #11 I11-F03)

- **First run:** an empty database opens a "create the Super Admin account" form. No demo accounts are created.
- **Password storage:** passwords are stored as salted PBKDF2-SHA256 (600,000 iterations, parameters kept in each hash) and compared in constant time. Older unsalted SHA-256 hashes still sign in once and are upgraded at that sign-in.
- **Password rules:** at least 10 characters; the published demo password `password` is never accepted for a new or changed password.
- **Demo accounts** (superadmin, chief, tech and viewer, password `password`) exist only in demo mode, for tests and demonstrations: `$env:FMIS_DEMO_USERS = "1"`. Outside demo mode that password is refused for every account. This includes databases seeded before this change.
- **Recovering an account** that still has the demo password, or a lost admin password (run on the same machine):

```powershell
python -m fmis.admin set-password --username superadmin
python -m fmis.admin create-admin --username <new-admin>
```

Tests: `tests/test_fmis_passwords.py` covers salting, wrong/unknown/inactive accounts, malformed hashes, legacy upgrade, demo-mode rules, the password policy, the first-run form and the recovery commands.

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
