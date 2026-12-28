"""Tests for the content pipeline: the real content passes, and each governance
rule rejects a deliberately broken copy.

Run: python -m unittest discover -s scripts/tests -v
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import mpr_content as mc  # noqa: E402
import build_pack  # noqa: E402
import import_content  # noqa: E402
import generate_questions as gen  # noqa: E402
import review_sheet  # noqa: E402
from question_templates import TEMPLATES  # noqa: E402


def load():
    return mc.load_content(ROOT)


def find(content, qid):
    return next(q for q in content.questions if q["id"] == qid)


def errors_for(content):
    return mc.validate(content).errors


def copy_tree():
    tmp = tempfile.TemporaryDirectory()
    dest = Path(tmp.name)
    for sub in ("content",):
        for path in (ROOT / sub).rglob("*.json"):
            if "dist" in path.relative_to(ROOT).parts:
                continue
            target = dest / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
    return tmp, dest


class RealContentTests(unittest.TestCase):
    def test_real_content_validates(self):
        report = mc.validate(load())
        self.assertEqual(report.errors, [], "\n".join(report.errors))

    def test_every_calculation_is_rechecked(self):
        content = load()
        calcs = [q for q in content.questions if q.get("classification") == "calculation"]
        report = mc.Report()
        self.assertEqual(mc.recalc(content.questions, report), len(calcs))
        self.assertEqual(report.errors, [])

    def test_preview_pack_excludes_drafts_and_release_is_empty(self):
        content = load()
        preview = mc.build_pack(content, "preview")
        ids = {q["id"] for q in preview["questions"]}
        self.assertNotIn("MP-SDI-9001", ids)
        self.assertTrue(all(q["review_status"] != "draft" for q in preview["questions"]))
        self.assertEqual(preview["stats"]["question_count"], len(ids))
        release = mc.build_pack(content, "release")
        self.assertEqual(release["stats"]["question_count"], 0, "nothing is human-approved yet")
        self.assertEqual(release["sets"][0]["selection"]["mode"], "topics")
        self.assertNotIn("SET-MOCK-A", {s["id"] for s in release["sets"]})

    def test_pack_question_carries_full_source_metadata(self):
        pack = mc.build_pack(load(), "preview")
        for q in pack["questions"]:
            for key in ("source_type", "source_title", "source_edition", "source_locator", "source_url",
                        "source_accessed_at", "provenance_note", "review_status", "last_verified_at", "content_version"):
                self.assertIn(key, q)
                self.assertIsNotNone(q[key], f"{q['id']} {key}")

    def test_pack_bytes_are_deterministic(self):
        a = mc.canonical_bytes(mc.build_pack(load(), "preview"))
        b = mc.canonical_bytes(mc.build_pack(load(), "preview"))
        self.assertEqual(mc.sha256_hex(a), mc.sha256_hex(b))

    def test_mock_sets_follow_irr_weights(self):
        content = load()
        topic_of = {q["id"]: q["topic_id"] for q in content.questions}
        for s in content.sets_doc["sets"]:
            if s["kind"] != "mock" or s["selection"]["mode"] != "explicit":
                continue
            ids = s["selection"]["question_ids"]
            counts = {t: 0 for t in mc.TOPIC_PREFIX}
            for qid in ids:
                counts[topic_of[qid]] += 1
            n = len(ids)
            self.assertEqual(counts["arithmetic"] / n, 0.10, s["id"])
            self.assertEqual(counts["code"] / n, 0.10, s["id"])
            self.assertEqual(counts["design_installation"] / n, 0.40, s["id"])
            self.assertEqual(counts["practical"] / n, 0.40, s["id"])

    def test_board_simulation_follows_the_prc_programme(self):
        """Order, hours and subjects as printed in the programme of July 11-12, 2026."""
        content = load()
        sessions = [s for s in mc.build_pack(content, "preview")["sets"] if s["id"].startswith("SET-BOARD-")]
        self.assertEqual(
            [(s["selection"]["topic_ids"], s["time_limit_minutes"]) for s in sessions],
            [(["arithmetic"], 120), (["design_installation"], 360), (["code"], 120), (["practical"], 360)],
        )
        weights = {t["id"]: t["official_weight_percent"] for t in content.topics_doc["topics"]}
        self.assertEqual([weights[s["selection"]["topic_ids"][0]] for s in sessions], [10, 40, 10, 40])
        self.assertTrue(all(s["shuffle_questions"] and s["shuffle_options"] for s in sessions))


class NegativeTests(unittest.TestCase):
    def assertRejected(self, content, fragment):
        errs = errors_for(content)
        self.assertTrue(any(fragment in e for e in errs), f"expected an error containing {fragment!r}, got {errs}")

    def test_duplicate_id(self):
        c = load()
        c.questions.append(copy.deepcopy(find(c, "MP-CODE-0001")))
        self.assertRejected(c, "duplicate id")

    def test_correct_option_must_exist(self):
        c = load()
        find(c, "MP-CODE-0001")["correct_option"] = "E"
        self.assertRejected(c, "correct_option is not one of the option keys")

    def test_unknown_source(self):
        c = load()
        find(c, "MP-CODE-0002")["source_id"] = "SRC-NOPE"
        self.assertRejected(c, "is not in sources.json")

    def test_law_question_needs_quote(self):
        c = load()
        find(c, "MP-CODE-0002").pop("source_quote")
        self.assertRejected(c, "verbatim source_quote")

    def test_ai_cannot_approve(self):
        c = load()
        q = find(c, "MP-SDI-0001")
        q["review_status"] = "approved"
        q["reviewer"] = {"name": "Claude Opus 5.5", "role": "AI assistant"}
        q["review_trail"] = q["review_trail"] + [{"date": "2026-12-22", "actor": "Claude Opus 5.5 (AI assistant)", "action": "approved"}]
        errs = errors_for(c)
        self.assertTrue(any("AI actor cannot record 'approved'" in e for e in errs), errs)
        self.assertTrue(any("cannot be set by an AI reviewer" in e for e in errs), errs)

    def test_human_approval_needs_named_reviewer(self):
        c = load()
        find(c, "MP-SDI-0001")["review_status"] = "approved"
        self.assertRejected(c, "needs a reviewer with name and role")

    def test_human_approval_accepted_when_recorded(self):
        c = load()
        q = find(c, "MP-SDI-0001")
        q["review_status"] = "approved"
        q["reviewer"] = {"name": "Juan Dela Cruz (test fixture)", "role": "Registered Master Plumber"}
        q["review_trail"] = q["review_trail"] + [{"date": "2026-12-22", "actor": "Juan Dela Cruz (test fixture)", "action": "approved"}]
        self.assertEqual(errors_for(c), [])

    def test_unverified_code_source_cannot_ship(self):
        c = load()
        q = find(c, "MP-SDI-9001")
        q["review_status"] = "ai_checked"
        q["last_verified_at"] = "2026-12-22"
        errs = errors_for(c)
        self.assertTrue(any("not_obtained" in e for e in errs), errs)
        self.assertTrue(any("cannot leave draft" in e for e in errs), errs)

    def test_forbidden_provenance_phrase(self):
        c = load()
        find(c, "MP-CODE-0003")["question_text"] += " (from the actual board exam)"
        self.assertRejected(c, "forbidden phrase 'actual board'")

    def test_markup_rejected(self):
        c = load()
        find(c, "MP-CODE-0003")["explanation"] = "<script>alert(1)</script>"
        self.assertRejected(c, "markup or control characters")

    def test_wrong_calculation_key_rejected(self):
        c = load()
        find(c, "MP-ARI-0005")["correct_option"] = "A"
        self.assertRejected(c, "correct option shows 9.05")

    def test_distractor_too_close_rejected(self):
        c = load()
        q = find(c, "MP-ARI-0006")
        q["options"][1]["text"] = "146 kPa"
        self.assertRejected(c, "distractor B (146.0) is within 2%")

    def test_unknown_check_function_rejected(self):
        c = load()
        find(c, "MP-ARI-0006")["check"]["fn"] = "__import__"
        self.assertRejected(c, "not a known check function")

    def test_calculation_needs_steps(self):
        c = load()
        find(c, "MP-ARI-0004")["solution_steps"] = []
        self.assertRejected(c, "non-empty solution_steps")

    def test_set_with_missing_question(self):
        c = load()
        c.sets_doc = copy.deepcopy(c.sets_doc)
        c.sets_doc["sets"][4]["selection"]["question_ids"][0] = "MP-ARI-0999"
        self.assertRejected(c, "question MP-ARI-0999 does not exist")

    def test_id_prefix_must_match_topic(self):
        c = load()
        find(c, "MP-CODE-0001")["topic_id"] = "practical"
        self.assertRejected(c, "does not match topic practical")

    def test_weights_must_total_100(self):
        c = load()
        c.topics_doc = copy.deepcopy(c.topics_doc)
        c.topics_doc["topics"][0]["official_weight_percent"] = 20
        self.assertRejected(c, "sum to 110")


class GeneratedQuestionTests(unittest.TestCase):
    """The weekly generator must never put a wrong, repeated or unclear question in the bank."""

    def test_every_template_makes_valid_questions(self):
        content = load()
        made = []
        for i, name in enumerate(TEMPLATES):
            taken: set[str] = set()
            rng = random.Random(i)
            for _ in range(25):
                q = gen.make(name, rng, taken)
                if q is None:
                    break
                taken.add(q["question_text"])
                made.append((name, q))
            self.assertGreaterEqual(len(taken), 5, f"{name} has too few number sets")
        numbers = dict.fromkeys(mc.TOPIC_PREFIX.values(), 5000)
        content.questions = []
        content.sets_doc["sets"] = [s for s in content.sets_doc["sets"] if s["selection"]["mode"] != "explicit"]
        for name, q in made:
            prefix = mc.TOPIC_PREFIX[q["topic_id"]]
            numbers[prefix] += 1
            content.questions.append({**gen.DEFAULTS, **q, "id": f"MP-{prefix}-{numbers[prefix]}", "_file": name})
        self.assertEqual(mc.validate(content).errors, [])
        for name, q in made:
            self.assertEqual(len(q["options"]), 4, name)
            self.assertEqual(len(q["distractor_notes"]), 3, name)
            self.assertTrue(q["solution_steps"], name)

    def test_a_wrong_template_answer_is_caught(self):
        content = load()
        q = next(q for q in content.questions if q.get("template") == "static_pressure")
        q["check"] = {**q["check"], "inputs": {**q["check"]["inputs"], "level_m": q["check"]["inputs"]["level_m"] + 1}}
        self.assertTrue(any(q["id"] in e for e in errors_for(content)))

    def test_same_bank_gives_same_questions(self):
        a = gen.generate([], [], 40, "seed")
        self.assertEqual(a, gen.generate([], [], 40, "seed"))
        self.assertEqual(len({q["question_text"] for q in a}), 40)

    def test_a_year_of_weekly_runs(self):
        tmp, dest = copy_tree()
        with tmp:
            path = dest / gen.FILE
            seen = {q["id"]: q["question_text"] for q in mc.read_json(path)["questions"]}
            fixed = {i for s in mc.load_content(dest).sets_doc["sets"] for i in s["selection"].get("question_ids", [])}
            start = mc.read_json(dest / "content" / "release.json")["pack_version"]
            for week in range(26):
                with contextlib.redirect_stdout(io.StringIO()):
                    code = gen.main(["--root", str(dest), "--count", "20", "--cap", "160", "--date", "2027-01-04", "--apply"])
                self.assertEqual(code, 0, f"week {week}")
                for q in mc.read_json(path)["questions"]:
                    self.assertEqual(seen.setdefault(q["id"], q["question_text"]), q["question_text"], "an id was reused")
            final = mc.load_content(dest)
            self.assertEqual(mc.validate(final).errors, [])
            self.assertEqual(final.release["pack_version"], start + 26)
            self.assertLessEqual(len(mc.read_json(path)["questions"]), 160)
            self.assertLessEqual(fixed, {q["id"] for q in final.questions})

    def test_dry_run_writes_nothing_and_a_broken_bank_is_refused(self):
        tmp, dest = copy_tree()
        with tmp, contextlib.redirect_stdout(io.StringIO()):
            path = dest / gen.FILE
            before = path.read_bytes()
            self.assertEqual(gen.main(["--root", str(dest), "--count", "5"]), 0)
            self.assertEqual(path.read_bytes(), before)
            doc = json.loads(before)
            doc["questions"][0]["correct_option"] = "Z"
            path.write_text(json.dumps(doc), encoding="utf-8")
            broken = path.read_bytes()
            self.assertEqual(gen.main(["--root", str(dest), "--count", "5", "--apply"]), 1)
            self.assertEqual(path.read_bytes(), broken)


class BuildAndImportTests(unittest.TestCase):
    def test_build_writes_matching_manifest_and_refuses_silent_overwrite(self):
        tmp, dest = copy_tree()
        with tmp:
            self.assertEqual(build_pack.main(["--root", str(dest), "--channel", "preview"]), 0)
            out = dest / "content" / "dist" / "preview"
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            data = (out / manifest["pack_file"]).read_bytes()
            self.assertEqual(mc.sha256_hex(data), manifest["sha256"])
            self.assertEqual(len(data), manifest["size_bytes"])
            # Change content without bumping pack_version: the build must refuse.
            qfile = dest / "content" / "questions" / "code.json"
            doc = json.loads(qfile.read_text(encoding="utf-8"))
            doc["questions"][0]["explanation"] += " Edited."
            qfile.write_text(json.dumps(doc), encoding="utf-8")
            self.assertEqual(build_pack.main(["--root", str(dest), "--channel", "preview"]), 1)
            rel = dest / "content" / "release.json"
            release = json.loads(rel.read_text(encoding="utf-8"))
            release["pack_version"] += 1
            rel.write_text(json.dumps(release), encoding="utf-8")
            self.assertEqual(build_pack.main(["--root", str(dest), "--channel", "preview"]), 0)
            self.assertTrue((out / f"pack-v{release['pack_version']}.json").exists())
            self.assertEqual(build_pack.main(["--root", str(dest), "--channel", "preview", "--keep", "1"]), 0)
            self.assertEqual([p.name for p in out.glob("pack-v*.json")], [f"pack-v{release['pack_version']}.json"])

    def test_import_dry_run_apply_and_refusals(self):
        tmp, dest = copy_tree()
        with tmp:
            staged = copy.deepcopy(mc.read_json(dest / "content" / "questions" / "code.json"))
            new_q = copy.deepcopy(staged["questions"][0])
            new_q["id"] = "MP-CODE-0912"
            new_q["question_text"] = "Test import: by what short title is RA 1378 known?"
            staged["questions"] = [new_q]
            staging = dest / "staging.json"
            staging.write_text(json.dumps(staged), encoding="utf-8")
            self.assertEqual(import_content.main([str(staging), "--root", str(dest)]), 0)
            self.assertNotIn("MP-CODE-0912", {q["id"] for q in mc.load_content(dest).questions})
            self.assertEqual(import_content.main([str(staging), "--root", str(dest), "--apply"]), 0)
            self.assertIn("MP-CODE-0912", {q["id"] for q in mc.load_content(dest).questions})
            self.assertEqual(mc.validate(mc.load_content(dest)).errors, [])
            # Re-import of the same id without --replace is refused.
            self.assertEqual(import_content.main([str(staging), "--root", str(dest), "--apply"]), 1)
            # A human-review status cannot be imported.
            staged["questions"][0]["id"] = "MP-CODE-0913"
            staged["questions"][0]["review_status"] = "approved"
            staging.write_text(json.dumps(staged), encoding="utf-8")
            self.assertEqual(import_content.main([str(staging), "--root", str(dest), "--apply"]), 1)
            # An invalid item is refused and nothing is written.
            staged["questions"][0]["review_status"] = "ai_checked"
            staged["questions"][0]["correct_option"] = "Z"
            staging.write_text(json.dumps(staged), encoding="utf-8")
            self.assertEqual(import_content.main([str(staging), "--root", str(dest), "--apply"]), 1)
            self.assertNotIn("MP-CODE-0913", {q["id"] for q in mc.load_content(dest).questions})


class ReviewSheetTests(unittest.TestCase):
    """The sheet a Master Plumber signs must show everything the app would show under their name."""

    def test_every_question_is_shown_whole(self):
        text = review_sheet.sheet(ROOT, "preview")
        questions = mc.build_pack(load(), "preview")["questions"]
        self.assertEqual(text.count('<div class="q"'), len(questions))
        for q in questions:
            card = text.split(f'<div class="q" id="{q["id"]}">')[1].split("</div>")[0]
            right = next(o["text"] for o in q["options"] if o["key"] == q["correct_option"])
            self.assertEqual(card.count("<li"), len(q["options"]), q["id"])
            self.assertIn(f'<li class=key>{q["correct_option"]}. {review_sheet.rich(right)}</li>', card)
            shown = [q["question_text"], q["explanation"], q["source_locator"], q["formula"], q["source_quote"]]
            for wanted in shown + q["given_data"] + q["assumptions"] + q["solution_steps"] + list(q["distractor_notes"].values()):
                self.assertIn(review_sheet.rich(wanted or ""), card, q["id"])

    def test_every_live_task_is_listed_with_its_answer(self):
        kinds = review_sheet.live_tasks(ROOT)
        self.assertGreaterEqual(len(kinds), 27)
        self.assertEqual(len({k[0] for k in kinds}), len(kinds))
        for name, ask, answer in kinds:
            self.assertGreater(min(len(ask), len(answer)), 20, name)
            self.assertNotIn("$", ask + answer, name)

    def test_it_says_nothing_is_approved_until_something_is(self):
        self.assertIn("No licensed Master Plumber has checked them yet.", review_sheet.sheet(ROOT, "preview"))


if __name__ == "__main__":
    unittest.main()
