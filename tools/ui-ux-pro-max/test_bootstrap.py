"""Regression tests for the UI UX Pro Max bootstrap preview step.

Defect (reproduced 2026-12-14): the bootstrap previewed installs with
`uipro init --dry-run`, but pinned ui-ux-pro-max-cli 2.13.0-2.15.0 do not
accept that option ("error: unknown option '--dry-run'"), so no install could
ever pass its gate. The fix previews inside an empty scratch folder instead.

Run: python -m unittest tools/ui-ux-pro-max/test_bootstrap.py
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import bootstrap


class PreviewTests(unittest.TestCase):
    def test_bootstrap_never_passes_dry_run_to_installer(self):
        source = Path(bootstrap.__file__).read_text(encoding="utf-8")
        self.assertNotIn('"--dry-run"', source)

    def test_preview_runs_installer_only_in_scratch_folder(self):
        project = Path(tempfile.mkdtemp())
        seen = {}

        def fake_execute(args, *, cwd):
            seen["cwd"] = Path(cwd)
            skill = Path(cwd) / ".claude" / "skills" / "ui-ux-pro-max"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("ui-ux-pro-max", encoding="utf-8")
            return True, "Generated from templates"

        with mock.patch.object(bootstrap, "execute", side_effect=fake_execute):
            ok, files, _ = bootstrap.preview_install(["npx", "uipro", "init", "--ai", "claude"], "claude")

        self.assertTrue(ok)
        self.assertIn(".claude/skills/ui-ux-pro-max/SKILL.md", files)
        self.assertNotEqual(seen["cwd"].resolve(), project.resolve())
        self.assertEqual(list(project.iterdir()), [])

    def test_preview_fails_closed_when_skill_missing(self):
        with mock.patch.object(bootstrap, "execute", return_value=(True, "ok")):
            ok, files, log = bootstrap.preview_install(["npx", "uipro"], "claude")
        self.assertFalse(ok)
        self.assertIn("SKILL.md", log)


class OutputDecodingTests(unittest.TestCase):
    def test_execute_decodes_utf8_output_on_any_locale(self):
        # Defect (reproduced 2026-12-14): text=True used the Windows code page, so
        # UTF-8 box-drawing/tick characters from the installer were mis-decoded or
        # broke the reader thread, and the install then hung until its timeout.
        code = r"import sys; sys.stdout.buffer.write('\u2554\u2714 ok\n'.encode('utf-8'))"
        ok, output = bootstrap.execute([sys.executable, "-c", code], cwd=Path(tempfile.gettempdir()))
        self.assertTrue(ok)
        self.assertIn("\u2554\u2714 ok", output)


if __name__ == "__main__":
    unittest.main()
