"""Password storage and demo-account rules (Issue #11 I11-F03, FSIS-0805 scope: local sign-in).

Negative tests first: wrong, inactive, unknown, legacy, demo-password, weak and malformed cases must all fail
closed. Every test uses a temporary database; nothing touches the operator's real one.
"""
import hashlib
import io
import os
import sqlite3
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fmis import admin  # noqa: E402
from fmis.services import DEMO_PASSWORD, FMISService, PasswordPolicyError  # noqa: E402

STRONG = "correct-horse-battery-1"


class PasswordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "fmis.db")

    def tearDown(self):
        for s in getattr(self, "_services", []):
            s.close()
        self.tmp.cleanup()

    def svc(self, demo=False):
        s = FMISService(database_path=self.db, demo_users=demo)
        s.initialize()
        self._services = getattr(self, "_services", []) + [s]
        return s

    def sql(self, query, params=()):
        """Direct database access; the connection is closed so Windows can delete the temp file afterwards."""
        c = sqlite3.connect(self.db)
        try:
            row = c.execute(query, params).fetchone()
            c.commit()
            return row
        finally:
            c.close()

    def stored_hash(self, username):
        return self.sql("SELECT password_hash FROM users WHERE username = ?", (username,))[0]

    # ---- storage format
    def test_new_hashes_are_salted_pbkdf2_with_parameters(self):
        s = self.svc()
        s.create_user("a", STRONG, "Technician")
        s.create_user("b", STRONG, "Technician")
        ha, hb = self.stored_hash("a"), self.stored_hash("b")
        self.assertTrue(ha.startswith(f"pbkdf2_sha256${FMISService.PBKDF2_ITERATIONS}$"))
        self.assertNotEqual(ha, hb, "same password, different salt, different hash")
        self.assertNotIn(STRONG, ha)
        self.assertNotEqual(ha, hashlib.sha256(STRONG.encode()).hexdigest())
        self.assertGreaterEqual(FMISService.PBKDF2_ITERATIONS, 600_000)

    # ---- authentication, negative cases
    def test_wrong_unknown_inactive_and_non_string_fail(self):
        s = self.svc()
        user = s.create_user("ana", STRONG, "Technician")
        self.assertIsNotNone(s.authenticate("ana", STRONG))
        self.assertIsNone(s.authenticate("ana", STRONG + "x"))
        self.assertIsNone(s.authenticate("ana", ""))
        self.assertIsNone(s.authenticate("nobody", STRONG))
        self.assertIsNone(s.authenticate("ana", None))
        s.update_user_status(user["id"], False)
        self.assertIsNone(s.authenticate("ana", STRONG), "inactive accounts cannot sign in")

    def test_malformed_stored_hash_fails_closed(self):
        s = self.svc()
        s.create_user("ana", STRONG, "Technician")
        good = self.stored_hash("ana")
        _, _, salt, digest = good.split("$")
        for bad in ("pbkdf2_sha256$notanumber$xx$yy", "pbkdf2_sha256$1000$!!$!!", "plain-text", "",
                    f"pbkdf2_sha256$999999999${salt}${digest}",  # tampered work factor must not stall sign-in
                    f"pbkdf2_sha256$0${salt}${digest}"):
            self.sql("UPDATE users SET password_hash = ? WHERE username = 'ana'", (bad,))
            self.assertIsNone(s.authenticate("ana", STRONG), bad)

    def test_unknown_user_costs_a_full_hash_check(self):
        s = self.svc()
        s.create_user("ana", STRONG, "Technician")
        with mock.patch.object(FMISService, "_verify_password", wraps=FMISService._verify_password) as spy:
            self.assertIsNone(s.authenticate("nobody", STRONG))
        self.assertEqual(spy.call_count, 1, "a hash check runs even when the username does not exist")

    # ---- legacy unsalted SHA-256 rows (databases created before 2026-12-05)
    def test_legacy_hash_signs_in_once_then_is_upgraded(self):
        s = self.svc()
        self.sql("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", ("old", hashlib.sha256(STRONG.encode()).hexdigest(), "Technician"))
        self.assertIsNone(s.authenticate("old", "wrong-password-1"))
        self.assertTrue(len(self.stored_hash("old")) == 64, "a failed attempt does not touch the hash")
        self.assertIsNotNone(s.authenticate("old", STRONG))
        self.assertTrue(self.stored_hash("old").startswith("pbkdf2_sha256$"), "upgraded on successful sign-in")
        self.assertIsNotNone(s.authenticate("old", STRONG))

    def test_wrong_password_on_legacy_row_also_pays_the_pbkdf2_cost(self):
        # a legacy unsalted SHA-256 row verifies in microseconds; without the equaliser,
        # a wrong-password timing probe would single out accounts not yet upgraded past P1
        s = self.svc()
        self.sql("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                 ("legacy", hashlib.sha256(STRONG.encode()).hexdigest(), "Technician"))
        with mock.patch.object(FMISService, "_verify_password", wraps=FMISService._verify_password) as spy:
            self.assertIsNone(s.authenticate("legacy", "wrong-password-1"))
        self.assertEqual(spy.call_count, 2, "a legacy row with a wrong password also runs the dummy PBKDF2 check")
        # pbkdf2 branch: a wrong password already pays the cost once; no second verify needed
        s.create_user("new", STRONG, "Technician")
        with mock.patch.object(FMISService, "_verify_password", wraps=FMISService._verify_password) as spy:
            self.assertIsNone(s.authenticate("new", "wrong-password-1"))
        self.assertEqual(spy.call_count, 1, "a pbkdf2 wrong-password check already matches the dummy cost")

    # ---- demo accounts
    def test_no_demo_accounts_unless_demo_mode(self):
        self.assertEqual(self.svc(demo=False).count_users(), 0)

    def test_demo_mode_seeds_demo_accounts_once(self):
        s = self.svc(demo=True)
        self.assertEqual(s.count_users(), 4)
        self.assertEqual(s.authenticate("chief", DEMO_PASSWORD)["role"], "Chief Engineer")
        self.svc(demo=True)  # initialize again: no duplicates
        self.assertEqual(s.count_users(), 4)

    def test_demo_mode_follows_environment_variable(self):
        with mock.patch.dict(os.environ, {"FMIS_DEMO_USERS": "1"}):
            self.assertTrue(FMISService(database_path=self.db).demo_users)
        with mock.patch.dict(os.environ, {"FMIS_DEMO_USERS": "true"}):
            self.assertFalse(FMISService(database_path=self.db).demo_users, "only '1' turns demo mode on")
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertFalse(FMISService(database_path=self.db).demo_users)

    def test_old_seeded_database_refuses_published_password_outside_demo_mode(self):
        # an installation seeded before 2026-12-05: legacy SHA-256 of the published password
        s = self.svc()
        self.sql("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", ("superadmin", hashlib.sha256(DEMO_PASSWORD.encode()).hexdigest(), "Super Admin"))
        self.assertIsNone(s.authenticate("superadmin", DEMO_PASSWORD))
        self.assertTrue(s.is_demo_password_refused(DEMO_PASSWORD))
        self.assertEqual(len(self.stored_hash("superadmin")), 64, "refused sign-in does not upgrade the hash")
        uid = s.list_users()[0]["id"]
        s.set_password(uid, STRONG)
        self.assertIsNotNone(s.authenticate("superadmin", STRONG))
        self.assertIsNone(s.authenticate("superadmin", DEMO_PASSWORD))

    # ---- password rules
    def test_weak_or_demo_passwords_are_rejected(self):
        s = self.svc()
        for weak in ("short", "123456789", DEMO_PASSWORD):
            with self.assertRaises(PasswordPolicyError):
                s.create_user("ana", weak, "Technician")
        self.assertEqual(s.count_users(), 0)
        user = s.create_user("ana", STRONG, "Technician")
        with self.assertRaises(PasswordPolicyError):
            s.set_password(user["id"], "short")
        with self.assertRaises(KeyError):
            s.set_password(9999, STRONG)
        self.assertIsNone(s.create_user("", STRONG, "Technician"))

    def test_first_admin_only_on_an_empty_database(self):
        s = self.svc()
        admin_user = s.create_first_admin("  boss ", STRONG)
        self.assertEqual((admin_user["username"], admin_user["role"]), ("boss", "Super Admin"))
        with self.assertRaises(PermissionError):
            s.create_first_admin("second", STRONG)

    # ---- command-line recovery
    def run_cli(self, *args, password=STRONG):
        out = io.StringIO()
        code = admin.main([*args, "--db", self.db, "--password-stdin"], stdin=io.StringIO(password + "\n"), out=out)
        return code, out.getvalue()

    def test_cli_create_admin_and_set_password(self):
        self.assertEqual(self.run_cli("create-admin", "--username", "root")[0], 0)
        code, text = self.run_cli("create-admin", "--username", "root")
        self.assertEqual(code, 1)
        self.assertIn("already exists", text)
        self.assertEqual(self.run_cli("set-password", "--username", "root", password="another-strong-one")[0], 0)
        s = self.svc()
        self.assertIsNotNone(s.authenticate("root", "another-strong-one"))
        self.assertIsNone(s.authenticate("root", STRONG))

    def test_cli_refuses_weak_password_and_unknown_user(self):
        code, text = self.run_cli("create-admin", "--username", "root", password=DEMO_PASSWORD)
        self.assertEqual(code, 1)
        self.assertIn("refused", text)
        self.assertEqual(self.run_cli("set-password", "--username", "ghost")[0], 1)
        self.assertEqual(self.svc().count_users(), 0)

    def test_cli_strips_username_before_storing(self):
        # the Tk sign-in strips before looking up; a stored " root " would lock the account out
        code, text = self.run_cli("create-admin", "--username", "  root  ")
        self.assertEqual(code, 0)
        self.assertIn("'root'", text)
        row = self.sql("SELECT username FROM users WHERE username = ?", ("root",))
        self.assertIsNotNone(row, "stored username matches the stripped form the Tk UI looks up")
        self.assertIsNotNone(self.svc().authenticate("root", STRONG),
                             "the recovered account is reachable from the Tk UI (stripped sign-in)")
        # set-password also strips
        code, _ = self.run_cli("set-password", "--username", "  root  ", password="another-strong-one")
        self.assertEqual(code, 0)
        self.assertIsNotNone(self.svc().authenticate("root", "another-strong-one"))
        # a blank username is refused, not silently stored as an empty row
        out = io.StringIO()
        code = admin.main(["create-admin", "--username", "   ", "--db", self.db, "--password-stdin"],
                          stdin=io.StringIO(STRONG + "\n"), out=out)
        self.assertEqual(code, 1)
        self.assertIn("blank", out.getvalue())


def tk_available() -> bool:
    try:
        root = tk.Tk()
        root.destroy()
        return True
    except Exception:
        return False


@unittest.skipUnless(tk_available(), "no Tk display available")
class FirstRunUITests(unittest.TestCase):
    def setUp(self):
        import app as app_module
        self.app_module = app_module
        self.tmp = tempfile.TemporaryDirectory()
        self.root = tk.Tk()
        self.root.withdraw()
        self.app = app_module.FMISApp(self.root, database_path=os.path.join(self.tmp.name, "fmis.db"), demo_users=False)
        self.errors = []
        self._orig = app_module.messagebox.showerror
        app_module.messagebox.showerror = lambda title, msg, **k: self.errors.append(msg)

    def tearDown(self):
        self.app_module.messagebox.showerror = self._orig
        self.app.service.close()
        self.root.destroy()
        self.tmp.cleanup()

    def test_first_run_creates_super_admin_and_signs_in(self):
        self.assertTrue(hasattr(self.app, "password_repeat_var"), "empty database shows the first-run form")
        self.app.username_var.set("boss")
        self.app.password_var.set(STRONG)
        self.app.password_repeat_var.set(STRONG + "x")
        self.app.do_create_first_admin()
        self.assertEqual(self.app.service.count_users(), 0, "mismatched passwords create nothing")
        self.app.password_repeat_var.set(STRONG)
        self.app.do_create_first_admin()
        self.assertEqual(self.app.current_user["role"], "Super Admin")

    def test_first_run_rejects_demo_password(self):
        self.app.username_var.set("boss")
        self.app.password_var.set(DEMO_PASSWORD)
        self.app.password_repeat_var.set(DEMO_PASSWORD)
        self.app.do_create_first_admin()
        self.assertEqual(self.app.service.count_users(), 0)
        self.assertTrue(any("demo password" in e for e in self.errors))


if __name__ == "__main__":
    unittest.main()
