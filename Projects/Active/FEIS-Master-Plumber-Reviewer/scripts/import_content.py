#!/usr/bin/env python3
"""Import a staged batch of new or revised questions into the authored content.

The staging file has the same shape as a file in content/questions/:
  {"defaults": {...}, "questions": [ ... ]}

Each question is merged with the staging defaults. It goes into the question
file of its topic (content/questions/<topic>.json), or into
content/questions/_candidates/ when it is still a draft from secondary notes.
A question whose id already exists replaces the old one only with --replace,
and then only with a higher content_version. The whole content set is
re-validated as if the import had happened. Nothing is written unless the
result validates and --apply is given.

Imported items never arrive with a human-review status: an import of
technically_reviewed, code_checked or approved items is refused. Those
statuses are set by the named reviewer in a separate, reviewed commit.

Usage: python scripts/import_content.py STAGING.json [--apply] [--replace] [--root PATH]
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mpr_content as mc  # noqa: E402


def target_file(root: Path, q: dict) -> Path:
    if q.get("provenance_note") == "candidate_from_secondary_notes":
        return root / "content" / "questions" / "_candidates" / f"{q['topic_id']}_candidates.json"
    return root / "content" / "questions" / f"{q['topic_id']}.json"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staging")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args(argv)
    root = Path(args.root)

    staged_doc = mc.read_json(Path(args.staging))
    defaults = staged_doc.get("defaults", {})
    staged = []
    for raw in staged_doc.get("questions", []):
        q = dict(defaults)
        q.update(raw)
        staged.append(q)
    if not staged:
        print("nothing to import")
        return 1
    for q in staged:
        if q.get("review_status") in mc.HUMAN_REVIEW_STATUSES:
            print(f"refused: {q.get('id')} arrives as {q.get('review_status')}; human review statuses are not importable")
            return 1

    content = mc.load_content(root)
    existing = {q["id"]: q for q in content.questions}
    merged = [q for q in content.questions]
    plan: list[tuple[str, dict]] = []
    for q in staged:
        qid = q.get("id")
        if qid in existing:
            if not args.replace:
                print(f"refused: {qid} already exists (use --replace with a higher content_version)")
                return 1
            if not isinstance(q.get("content_version"), int) or q["content_version"] <= existing[qid].get("content_version", 0):
                print(f"refused: {qid} replacement must raise content_version above {existing[qid].get('content_version')}")
                return 1
            merged = [x for x in merged if x["id"] != qid]
            plan.append(("replace", q))
        else:
            plan.append(("add", q))
        q["_file"] = target_file(root, q).relative_to(root).as_posix() if q.get("topic_id") in mc.TOPIC_PREFIX else "?"
        merged.append(q)

    trial = copy.copy(content)
    trial.questions = merged
    report = mc.validate(trial)
    for e in report.errors:
        print(f"ERROR {e}")
    if not report.ok:
        print("import refused: the content would not validate")
        return 1
    for action, q in plan:
        print(f"{action:<8} {q['id']} -> {q['_file']} ({q.get('review_status')})")
    if not args.apply:
        print("dry run: validation passed; re-run with --apply to write")
        return 0

    by_file: dict[Path, list[tuple[str, dict]]] = {}
    for action, q in plan:
        by_file.setdefault(root / q["_file"], []).append((action, q))
    for path, items in by_file.items():
        doc = mc.read_json(path) if path.exists() else {"defaults": {}, "questions": []}
        file_defaults = doc.get("defaults", {})
        for action, q in items:
            stored = {k: v for k, v in q.items() if k != "_file" and file_defaults.get(k) != v}
            stored["id"] = q["id"]
            if action == "replace":
                doc["questions"] = [x for x in doc["questions"] if x.get("id") != q["id"]]
            doc["questions"].append(stored)
        doc["questions"].sort(key=lambda x: x["id"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {path.relative_to(root)}")
    print("applied. Next: run validate_content.py, increase pack_version in content/release.json, then build_pack.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
