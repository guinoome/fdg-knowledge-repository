#!/usr/bin/env python3
"""Recompute every calculation answer from its given data and print a table.

Each check names a function from mpr_content.CHECK_FUNCTIONS and supplies numbers
only; no content is evaluated as code. Exit code 0 only when every answer
matches and no distractor is within 2% of the answer.

Usage: python scripts/recalc_checks.py [--root PATH]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mpr_content as mc  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = parser.parse_args(argv)
    content = mc.load_content(Path(args.root))
    report = mc.Report()
    for q in content.questions:
        chk = q.get("check")
        if not chk:
            continue
        fn = mc.CHECK_FUNCTIONS.get(chk.get("fn"))
        value = fn(chk["inputs"]) if fn else float("nan")
        shown = {o["key"]: o["text"] for o in q["options"]}[q["correct_option"]]
        print(f"{q['id']:<12} {chk.get('fn', '?'):<20} recomputed={value:<12.6g} expected={chk.get('expected')!s:<8} key={q['correct_option']} '{shown}'")
    count = mc.recalc(content.questions, report)
    for e in report.errors:
        print(f"ERROR {e}")
    print(f"result: {'PASS' if report.ok else 'FAIL'} ({count} checks, {len(report.errors)} errors)")
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
