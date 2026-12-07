"""FMIS account administration from the command line (local machine only).

    python -m fmis.admin create-admin --username NAME [--db PATH]
    python -m fmis.admin set-password --username NAME [--db PATH]

The password is asked for twice without echo. --password-stdin reads it from standard input instead (for
scripts and tests); it is never taken from the command line, where it would land in shell history.
Use set-password to recover an account that still has the published demo password, which FMIS refuses
outside demo mode since 2026-12-05 (Issue #11 I11-F03).
"""
from __future__ import annotations

import argparse
import getpass
import sys
from typing import Optional, TextIO

from fmis.services import FMISService, PasswordPolicyError


def _read_password(from_stdin: bool, stdin: TextIO) -> str:
    if from_stdin:
        return stdin.readline().rstrip("\r\n")
    first = getpass.getpass("New password: ")
    if getpass.getpass("Repeat password: ") != first:
        raise ValueError("the two passwords do not match")
    return first


def main(argv: Optional[list] = None, stdin: TextIO = sys.stdin, out: TextIO = sys.stdout) -> int:
    ap = argparse.ArgumentParser(prog="python -m fmis.admin", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["create-admin", "set-password"])
    ap.add_argument("--username", required=True)
    ap.add_argument("--db", help="database file (default: the app's own database)")
    ap.add_argument("--password-stdin", action="store_true")
    a = ap.parse_args(argv)
    # the Tk sign-in strips before looking up (app.py do_login), and services.create_first_admin also strips;
    # match that here so " root " is not stored as a row no sign-in can ever reach
    username = (a.username or "").strip()
    if not username:
        out.write("refused: --username is blank\n")
        return 1
    if a.db is None:
        from fmis.paths import default_app_database_path  # same location the desktop app uses
        a.db = default_app_database_path()
    service = FMISService(database_path=a.db, demo_users=False)
    try:
        service.initialize()
        password = _read_password(a.password_stdin, stdin)
        if a.command == "create-admin":
            existing = [u for u in service.list_users() if u["username"] == username]
            if existing:
                out.write(f"user {username!r} already exists; use set-password\n")
                return 1
            service.create_user(username, password, "Super Admin", True)
            out.write(f"created Super Admin {username!r}\n")
            return 0
        user = next((u for u in service.list_users() if u["username"] == username), None)
        if user is None:
            out.write(f"no user {username!r}\n")
            return 1
        service.set_password(user["id"], password)
        out.write(f"password set for {username!r}\n")
        return 0
    except (PasswordPolicyError, ValueError) as e:
        out.write(f"refused: {e}\n")
        return 1
    finally:
        service.close()


if __name__ == "__main__":
    sys.exit(main())
