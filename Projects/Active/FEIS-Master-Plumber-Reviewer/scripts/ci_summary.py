#!/usr/bin/env python3
"""Summarise an Android CI run of the FEIS Master Plumber Reviewer.

Writes a Markdown summary to $GITHUB_STEP_SUMMARY (or stdout when run locally) and prints
GitHub annotations for compile errors and failed tests, so the outcome can be read from the
run page or the public checks API without downloading logs. Standard library only.
"""
from __future__ import annotations

import base64
import gzip
import hashlib
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_PREFIX = "Projects/Active/FEIS-Master-Plumber-Reviewer/"
COMPILE_RE = re.compile(r"^e: (?:file://)?(?P<path>.*?\.kts?):(?P<line>\d+):(?P<col>\d+) (?P<msg>.*)$")


def annotate(level: str, msg: str, path: str | None = None, line: str | None = None, title: str | None = None) -> None:
    props = []
    if path:
        rel = path.replace("\\", "/")
        idx = rel.find(REPO_PREFIX)
        props.append("file=" + (rel[idx:] if idx >= 0 else rel))
    if line:
        props.append(f"line={line}")
    if title:
        props.append("title=" + title.replace(",", " ").replace("::", ":"))
    clean = msg.replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    print(f"::{level} {','.join(props)}::{clean}" if props else f"::{level}::{clean}")


def read(name: str) -> str:
    p = ROOT / name
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def gradle_failures(log: str) -> list[str]:
    out, grab = [], 0
    for line in log.splitlines():
        if line.startswith("* What went wrong:"):
            grab = 6
            continue
        if grab:
            if line.startswith("* Try:") or not line.strip():
                grab = 0
                continue
            out.append(line)
            grab -= 1
    return out


def main() -> int:
    md: list[str] = ["## FEIS Master Plumber Reviewer: Android CI", ""]
    errors = 0

    for step, logname in (("build", "build.log"), ("tests", "test.log"), ("lint", "lint.log")):
        log = read(logname)
        status = "not run" if not log else ("passed" if "BUILD SUCCESSFUL" in log else "FAILED")
        md.append(f"- **{step}**: {status}")
        compile_errors = [m for m in (COMPILE_RE.match(l) for l in log.splitlines()) if m]
        for m in compile_errors[:40]:
            annotate("error", m["msg"], m["path"], m["line"], title=f"Kotlin ({step})")
            errors += 1
        if compile_errors:
            md += ["", f"<details><summary>{len(compile_errors)} compile errors ({step})</summary>", "", "```"]
            md += [f"{m['path'].split(REPO_PREFIX)[-1]}:{m['line']} {m['msg']}" for m in compile_errors[:80]]
            md += ["```", "</details>", ""]
        if status == "FAILED":
            fails = gradle_failures(log)
            if fails:
                annotate("error", "\n".join(fails)[:1500], title=f"Gradle {step} failed")
                md += ["", "```", *fails[:30], "```", ""]

    results = sorted((ROOT / "app/build/test-results").rglob("TEST-*.xml"))
    total = failed = skipped = 0
    failures: list[tuple[str, str]] = []
    per_class: list[tuple[str, int, int]] = []
    for f in results:
        suite = ET.parse(f).getroot()
        t, fl = int(suite.get("tests", 0)), int(suite.get("failures", 0)) + int(suite.get("errors", 0))
        total, failed, skipped = total + t, failed + fl, skipped + int(suite.get("skipped", 0))
        per_class.append((suite.get("name", f.stem).split(".")[-1], t, fl))
        for case in suite.iter("testcase"):
            for bad in list(case.findall("failure")) + list(case.findall("error")):
                trace = (bad.text or "").splitlines()
                ours = [l.strip() for l in trace if "ph.fdg." in l][:12]
                head = [l.strip() for l in trace[:8]]
                detail = "\n".join(dict.fromkeys(head + ours))
                failures.append((f"{case.get('classname', '').split('.')[-1]}.{case.get('name')}", detail[:2500] or (bad.get("message") or "")))
    if results:
        md += ["", f"### Tests: {total - failed - skipped} passed, {failed} failed, {skipped} skipped", ""]
    if per_class:
        md += ["| Test class | Tests | Failed |", "|---|---:|---:|"] + [f"| {n} | {t} | {fl} |" for n, t, fl in per_class]
    for name, msg in failures[:30]:
        annotate("error", msg or "failed", title=f"Test failed: {name}")
        errors += 1
    if failures:
        md += ["", "<details><summary>Failures</summary>", ""]
        md += [f"- `{n}`: {m.splitlines()[0][:300] if m else ''}" for n, m in failures]
        md += ["", "</details>"]

    lint = ROOT / "app/build/reports/lint-results-debug.xml"
    if lint.is_file():
        issues = ET.parse(lint).getroot().findall("issue")
        sev: dict[str, int] = {}
        for i in issues:
            sev[i.get("severity", "?")] = sev.get(i.get("severity", "?"), 0) + 1
        md += ["", "### Lint: " + (", ".join(f"{v} {k.lower()}" for k, v in sorted(sev.items())) or "no issues"), ""]
        by_id: dict[str, int] = {}
        for i in issues:
            key = f"{i.get('severity')}/{i.get('id')}"
            by_id[key] = by_id.get(key, 0) + 1
        annotate("notice", (", ".join(f"{v} {k.lower()}" for k, v in sorted(sev.items())) or "no issues") + " | " +
                 "; ".join(f"{k} x{v}" for k, v in sorted(by_id.items())), title="Lint summary")
        for i in issues:
            if i.get("severity") in ("Error", "Fatal"):
                loc = i.find("location")
                annotate("error", f"{i.get('id')}: {i.get('message')}", loc.get("file") if loc is not None else None,
                         loc.get("line") if loc is not None else None, title="Lint")
            elif i.get("severity") == "Warning":
                loc = i.find("location")
                annotate("warning", f"{i.get('id')}: {i.get('message')}", loc.get("file") if loc is not None else None,
                         loc.get("line") if loc is not None else None, title="Lint")

    apks = sorted((ROOT / "app/build/outputs/apk").rglob("*.apk"))
    for apk in apks:
        digest = hashlib.sha256(apk.read_bytes()).hexdigest()
        md += ["", f"### APK `{apk.name}`: {apk.stat().st_size:,} bytes, SHA-256 `{digest}` (built, not uploaded)"]
        annotate("notice", f"{apk.name} {apk.stat().st_size} bytes sha256 {digest}", title="APK built")
    for schema in sorted((ROOT / "app/schemas").rglob("*.json")):
        digest = hashlib.sha256(schema.read_bytes()).hexdigest()
        md += [f"- Room schema `{schema.relative_to(ROOT).as_posix()}` SHA-256 `{digest}`"]
        # The exported schema is the baseline every future migration is tested against. Carry it
        # in an annotation (gzip, base64) so it can be read back without signing in or uploading
        # a build artifact, then committed.
        packed = base64.b64encode(gzip.compress(schema.read_bytes(), mtime=0)).decode("ascii")
        annotate("notice", packed, title=f"Room schema {schema.relative_to(ROOT).as_posix()} sha256 {digest}")
    if results or apks:  # the lint machine has neither
        annotate("notice", f"tests {total - failed - skipped} passed, {failed} failed, {skipped} skipped; apks {len(apks)}", title="Summary")

    text = "\n".join(md) + "\n"
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with open(target, "a", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
