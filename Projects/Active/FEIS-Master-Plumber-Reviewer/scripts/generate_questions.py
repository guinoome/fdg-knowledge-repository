#!/usr/bin/env python3
"""Add freshly numbered calculation questions to the bank, checked and ready to pack.

Chooses the templates used least so far, draws new numbers, works out the answer, the
usual wrong answers and the solution, and appends the questions to
content/questions/generated.json. It then raises pack_version. Nothing is written unless
the whole bank still validates and every answer agrees with its independent recalculation.

The draw depends only on what is already in the bank, so the same start gives the same
questions. When the bank holds more than --cap generated questions, the oldest are left
out of the next pack: phones retire them, and past results still show them.

Usage: python scripts/generate_questions.py --count 10 [--date YYYY-MM-DD] [--cap 240] [--apply] [--root PATH]
"""

from __future__ import annotations

import argparse
import datetime
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mpr_content as mc  # noqa: E402
from question_templates import TEMPLATES, Unsuitable  # noqa: E402

FILE = "content/questions/generated.json"
FIRST_NUMBER = 1001          # written questions use 0001-0999 in each topic
TEMPLATES_CHECKED = "2026-12-22"
DEFAULTS = {
    "content_version": 1,
    "classification": "calculation",
    "provenance_note": "original",
    "provenance_label": "Original practice question (generated numbers)",
    "review_status": "ai_checked",
    "last_verified_at": TEMPLATES_CHECKED,
    "review_trail": [
        {"date": TEMPLATES_CHECKED, "actor": "Claude Opus 5.6 (AI assistant, not a licensed professional)", "action": "source_matched",
         "note": "The problem type, its formula and its wrong-answer notes were written for this app and matched to the cited source."},
        {"date": TEMPLATES_CHECKED, "actor": "scripts/generate_questions.py (automatic)", "action": "drafted",
         "note": "Numbers drawn automatically. The answer is computed by the template and again by a separate function; both must agree."},
    ],
}


def make(name: str, rng: random.Random, taken: set[str]) -> dict | None:
    """One question from a template, or None if it has no unused, sound set of numbers left."""
    for _ in range(300):
        try:
            t = TEMPLATES[name](rng)
        except Unsuitable:
            continue
        if t["text"] in taken:
            continue
        value, shown = t["answer"]
        wrong: list[tuple[str, str]] = []
        values = [mc.first_number(shown)]
        for v, text, note in t["wrong"]:
            n = mc.first_number(text)
            # Wrong answers must be clearly different from the right one and from each other.
            if n and v > 0 and all(mc.rel_diff(n, other) >= 0.03 for other in values):
                wrong.append((text, note))
                values.append(n)
            if len(wrong) == 3:
                break
        if len(wrong) < 3:
            continue
        options = [(shown, None)] + wrong
        rng.shuffle(options)
        keyed = list(zip("ABCD", options))
        return {
            "template": name,
            "topic_id": t["topic"],
            "subtopic": t["subtopic"],
            "tags": t["tags"],
            "difficulty": t["difficulty"],
            "question_text": t["text"],
            "options": [{"key": k, "text": o[0]} for k, o in keyed],
            "correct_option": next(k for k, o in keyed if o[1] is None),
            "given_data": t["given"],
            "assumptions": t["assumptions"],
            "formula": t["formula"],
            "solution_steps": t["steps"],
            "explanation": t["explanation"],
            "distractor_notes": {k: o[1] for k, o in keyed if o[1] is not None},
            "check": {"fn": t["fn"], "inputs": t["inputs"], "expected": float(f"{value:.7g}"), "rel_tol": 0.00001},
            "source_id": t["source"],
            "source_locator": t["locator"],
            "secondary_refs": [{"source_id": "SRC-PRB-SYLLABI-1995", "locator": t["syllabus"]}],
        }
    return None


def generate(existing: list[dict], everything: list[dict], count: int, seed: str) -> list[dict]:
    rng = random.Random(seed)
    used = Counter(q.get("template") for q in existing)
    taken = {q["question_text"] for q in everything}
    numbers = {p: FIRST_NUMBER - 1 for p in mc.TOPIC_PREFIX.values()}
    for q in existing:
        m = mc.ID_RE.match(q["id"])
        numbers[m.group(1)] = max(numbers[m.group(1)], int(m.group(2)))
    order = {name: i for i, name in enumerate(TEMPLATES)}
    exhausted: set[str] = set()
    out: list[dict] = []
    while len(out) < count and len(exhausted) < len(TEMPLATES):
        name = min((n for n in TEMPLATES if n not in exhausted), key=lambda n: (used[n], order[n]))
        q = make(name, rng, taken)
        if q is None:
            exhausted.add(name)
            continue
        prefix = mc.TOPIC_PREFIX[q["topic_id"]]
        numbers[prefix] += 1
        out.append({"id": f"MP-{prefix}-{numbers[prefix]:04d}", **q})
        taken.add(q["question_text"])
        used[name] += 1
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--cap", type=int, default=240, help="most generated questions to keep in the bank")
    parser.add_argument("--date", default=None, help="release date for the new pack (default: today, UTC)")
    parser.add_argument("--apply", action="store_true", help="write the files; without it, only show what would be added")
    args = parser.parse_args(argv)
    if not 1 <= args.count <= 200 or args.cap < args.count:
        print("refused: --count must be 1-200 and no larger than --cap")
        return 2
    day = args.date or datetime.datetime.now(datetime.timezone.utc).date().isoformat()

    root = Path(args.root)
    path = root / FILE
    doc = mc.read_json(path) if path.exists() else {"defaults": DEFAULTS, "questions": []}
    content = mc.load_content(root)
    before = mc.validate(content)
    if not before.ok:
        print("refused: the bank does not validate as it stands:", *before.errors[:5], sep="\n  ")
        return 1

    version = content.release["pack_version"] + 1
    new = generate(doc["questions"], content.questions, args.count, f"mpr-pack-{version}")
    if not new:
        print("no unused numbers are left in any template; add templates or widen their ranges")
        return 1
    in_sets = {qid for s in content.sets_doc["sets"] for qid in s["selection"].get("question_ids", [])}
    kept = doc["questions"] + new
    surplus = len(kept) - args.cap
    dropped = []
    for q in list(doc["questions"]):
        if surplus <= 0:
            break
        if q["id"] not in in_sets:  # a fixed exam never loses a question
            kept.remove(q)
            dropped.append(q["id"])
            surplus -= 1
    doc["questions"] = kept

    merged = [{**doc["defaults"], **q, "_file": FILE} for q in kept]
    content.questions = [q for q in content.questions if q["_file"] != FILE] + merged
    content.release = {**content.release, "pack_version": version, "released_at": day}
    after = mc.validate(content)
    if not after.ok:
        print("refused: the new questions would not validate:", *after.errors[:10], sep="\n  ")
        return 1

    for q in new:
        shown = next(o["text"] for o in q["options"] if o["key"] == q["correct_option"])
        print(f"{q['id']}  {q['template']:<20} {shown}")
    print(f"{len(new)} new, {len(dropped)} retired, {len(content.questions)} in the bank, pack v{version} ({day})")
    if not args.apply:
        print("dry run: nothing written (use --apply)")
        return 0
    path.write_bytes(mc.canonical_bytes(doc))
    (root / "content" / "release.json").write_text(json.dumps(content.release, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
