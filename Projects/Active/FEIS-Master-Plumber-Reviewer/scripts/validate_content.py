#!/usr/bin/env python3
"""Validate all authored content. Exit code 0 only when there are no errors.

Usage: python scripts/validate_content.py [--root PATH]
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mpr_content as mc  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = parser.parse_args(argv)
    content = mc.load_content(Path(args.root))
    report = mc.validate(content)
    statuses = Counter(q.get("review_status") for q in content.questions)
    topics = Counter(q.get("topic_id") for q in content.questions)
    print(f"questions: {len(content.questions)}  by status: {dict(sorted(statuses.items()))}")
    print(f"by topic: {dict(sorted(topics.items()))}")
    print(f"sources: {len(content.sources)}  sets: {len(content.sets_doc.get('sets', []))}")
    for w in report.warnings:
        print(f"WARNING {w}")
    for e in report.errors:
        print(f"ERROR {e}")
    print(f"result: {'PASS' if report.ok else 'FAIL'} ({len(report.errors)} errors, {len(report.warnings)} warnings)")
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
