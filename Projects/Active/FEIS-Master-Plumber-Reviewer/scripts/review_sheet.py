#!/usr/bin/env python3
"""Writes a printable check sheet of a question pack for a licensed Master Plumber.

Every question is shown with its options, the answer the app marks as right, the explanation, the
working and the source, followed by boxes to tick and a line for notes. The kinds of live exam
task follow, and a sign-off page to fill in by hand. The sheet records nothing by itself: a
question becomes "approved" only when a person enters that review in the question bank
(docs/CONTENT_GOVERNANCE.md, section 2).

Usage: python scripts/review_sheet.py OUT.html [--channel preview] [--root PATH]
Then open OUT.html in a browser and print it, or save it as a PDF. Paper size: A4.
"""

from __future__ import annotations

import argparse
import json
import re
from html import escape
from pathlib import Path

BOXES = '<p class="tick">&#9744; Right &nbsp; &#9744; Right, but fix the wording &nbsp; &#9744; Wrong &nbsp; &#9744; Leave it out</p><p class="note">Note:</p>'

CSS = """
@page { size: A4; margin: 14mm 14mm 16mm; @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 8pt sans-serif; } }
body { font: 9pt/1.32 "Segoe UI", Roboto, Arial, sans-serif; color: #111; max-width: 182mm; margin: 0 auto; }
h1 { font-size: 19pt; margin: 0 0 2mm; } h2 { font-size: 13pt; margin: 8mm 0 2mm; break-after: avoid; }
p { margin: 0 0 1.2mm; } ol, ul { margin: 0 0 2mm; padding-left: 6mm; }
.q { border: 1px solid #999; border-radius: 2mm; padding: 1.8mm 2.5mm; margin: 0 0 2.2mm; break-inside: avoid; }
.id { float: right; font-size: 8pt; color: #444; padding-left: 4mm; } .ask { font-weight: 600; } sup { line-height: 0; }
.key { font-weight: 700; } .key::after { content: "  \\2190 answer in the app"; font-weight: 400; font-size: 8pt; }
.opts { list-style: none; padding-left: 2mm; margin-bottom: 1mm; display: grid; grid-template-columns: 1fr 1fr; column-gap: 5mm; } .opts.long { display: block; } .small { font-size: 8pt; color: #333; }
.tick { border-top: 1px dashed #999; padding-top: 1mm; margin: 1mm 0 0; } .note { border-bottom: 1px solid #aaa; min-height: 5.5mm; }
table { border-collapse: collapse; width: 100%; } td, th { border: 1px solid #999; padding: 1.2mm 1.6mm; text-align: left; vertical-align: top; } tr { break-inside: avoid; }
.sign { break-before: page; } .line { border-bottom: 1px solid #333; height: 9mm; }
"""


def rich(text: str) -> str:
    """Safe HTML, with m^3 written as a raised 3."""
    return re.sub(r"\^(-?\d+)", r"<sup>\1</sup>", escape(text))


def part(title: str, items: list[str]) -> str:
    return f"<b>{title}:</b> {'; '.join(rich(i) for i in items)}. " if items else ""


def card(number: int, q: dict, method: str | None = None) -> str:
    long = " long" if max(len(o["text"]) for o in q["options"]) > 45 else ""
    options = "".join(
        f'<li{" class=key" if o["key"] == q["correct_option"] else ""}>{o["key"]}. {rich(o["text"])}</li>' for o in q["options"])
    working = (part("Given", q["given_data"]) + part("Assumed", q["assumptions"])
               + part("Formula", [q["formula"]] if q.get("formula") else []) + part("Working", q["solution_steps"]))
    quote = f' &ldquo;{rich(q["source_quote"])}&rdquo;' if q.get("source_quote") else ""
    others = " ".join(f"<b>Not {k}:</b> {rich(v)}" for k, v in sorted((q.get("distractor_notes") or {}).items()))
    also = "; ".join(f'{r["source_title"]}, {r["locator"]}' for r in q.get("secondary_refs", []))
    return (
        f'<div class="q" id="{q["id"]}"><span class="id">{q["id"]}{" &middot; method: " + escape(method) if method else ""}</span>'
        f'<p class="ask">{number}. {rich(q["question_text"])}</p><ul class="opts{long}">{options}</ul>'
        f'<p><b>Why:</b> {rich(q["explanation"])}</p>' + (f'<p class="small">{working}</p>' if working else "")
        + (f'<p class="small">{others}</p>' if others else "")
        + f'<p class="small"><b>Source:</b> {rich(q["source_title"])}, {rich(q["source_locator"])}.{quote}'
        + (f" <b>See also:</b> {rich(also)}." if also else "") + f"</p>{BOXES}</div>")


def live_tasks(root: Path) -> list[tuple[str, str, str]]:
    """(name, what it asks, how the app answers) of each kind of live exam task, read from the app's own source."""
    text = (root / "app/src/main/java/ph/fdg/feis/mpreviewer/live/LiveExam.kt").read_text(encoding="utf-8")
    plain = lambda s: re.sub(r"\$\{[^}]*\}|\$\w+", "\u2026", s)  # noqa: E731  a number drawn by the app
    word = r'"((?:[^"\\]|\\.)*)"'
    found = []
    for block in re.split(r"\n {8}Template\(", text)[1:]:
        ask = re.search(r'r\.value\(\s*"([\w-]+)", "\w+", ' + word, block)
        why = re.search(r'",\n\s+' + word + r",\n\s+" + word + r",\s+listOf\(", block)
        found.append((ask[1], plain(ask[2]), f"{why[2]}. {why[1]}"))
    found += [("name-" + m[1], m[2], m[3]) for m in re.finditer(r"\n\s+name\(" + ", ".join([word] * 3), text)]
    found += [("fault-" + m[1], f"Find the fault: {m[3]}.", m[4]) for m in re.finditer(r"\n\s+fault\(" + ", ".join([word] * 4), text)]
    found += [("path-" + m[1], m[2], m[3]) for m in re.finditer(r"\n\s+path\(" + ", ".join([word] * 3), text)]
    return found


def sheet(root: Path, channel: str) -> str:
    folder = root / "content/dist" / channel
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    pack = json.loads((folder / manifest["pack_file"]).read_text(encoding="utf-8"))
    generated = json.loads((root / "content/questions/generated.json").read_text(encoding="utf-8"))["questions"]
    method = {q["id"]: q["template"] for q in generated}
    made = [q for q in pack["questions"] if q["id"] in method]
    signed = sum(q["review_status"] == "approved" for q in pack["questions"])
    so_far = f"A person has approved {signed} of them so far." if signed else "No licensed Master Plumber has checked them yet."
    kinds = live_tasks(root)
    out = [
        f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Question check, pack {pack["pack_version"]}</title><style>{CSS}</style></head><body>',
        "<h1>Master Plumber Reviewer: question check</h1>",
        f'<p>Question pack {pack["pack_version"]} ({pack["channel"]}), {len(pack["questions"])} questions, and {len(kinds)} kinds of live exam task.</p>',
        "<h2>What this is</h2>",
        "<p>The Master Plumber Reviewer is a free study app. An AI assistant wrote these questions and checked them against the sources shown. "
        f"<b>{so_far}</b> Checking them is what you are asked to do.</p>",
        f'<p class="small">{escape(pack["disclaimer"])}</p>',
        "<h2>What to do</h2><ol>",
        "<li>Read each question. The arrow shows the answer the app marks as right.</li>",
        "<li>Tick one box. If you tick anything but <b>Right</b>, write a short note. If a rule has changed, say which one.</li>",
        f"<li>{len(made)} of the questions are calculations with numbers drawn by a program. They use {len({method[q['id']] for q in made})} methods, "
        "and questions with the same method stand together: check the method once, then the numbers of each.</li>",
        "<li>The live exam is easiest to check in the app itself, which also shows the source of each task: Master Plumber Reviewer, then Live exam. Its list is near the end.</li>",
        "<li>Fill in and sign the last page. You can stop at any point: say there how far you got.</li></ol>",
        "<h2>What your signature means</h2>",
        "<p>You checked the questions you ticked <b>Right</b>, with their explanations. It is not a seal on a plan, "
        "and it is not an approval by the Professional Regulation Commission or the Board.</p>",
        "<p>The app calls a question approved only if it can name the person who approved it, and those names are public. "
        "The last page asks whether yours may be used. You can say no and still send corrections.</p>",
    ]
    number = 0
    for topic in pack["topics"]:
        mine = [q for q in pack["questions"] if q["topic_id"] == topic["id"]]
        mine.sort(key=lambda q: (method.get(q["id"], ""), q["id"]))
        out.append(f'<h2>{escape(topic["title"])} ({len(mine)})</h2>')
        for q in mine:
            number += 1
            out.append(card(number, q, method.get(q["id"])))
    out.append(f"<h2>Live exam: {len(kinds)} kinds of task</h2><p>Three dots (\u2026) stand for a number the app draws anew each time.</p>")
    out.append("<table><tr><th>Task</th><th>What it asks</th><th>How the app answers</th><th>Right</th><th>Note</th></tr>")
    out += [f'<tr><td>{escape(i)}</td><td>{rich(t)}</td><td>{rich(why)}</td><td>&#9744;</td><td style="width:32mm"></td></tr>' for i, t, why in kinds]
    out.append(
        '</table><div class="sign"><h2>Sign-off, to be filled in by the reviewer</h2>'
        "<p>I checked the questions and tasks I marked above, up to number ________, as a licensed Master Plumber.</p>"
        "<table>" + "".join(f'<tr><th style="width:62mm">{t}</th><td class="line"></td></tr>' for t in (
            "Full name", "Professional licence number", "Licence valid until", "Date of this check", "Signature"))
        + "</table><p style='margin-top:4mm'><b>May your name and role be shown to the public</b> as the person who approved the questions you ticked "
        "<b>Right</b>, in the app and in its open files on the internet?</p>"
        "<p>&#9744; Yes &nbsp;&nbsp; &#9744; No. Use my corrections, but do not name me. The questions then stay marked as not yet approved.</p>"
        '<p class="small">Your licence number and signature are used only to confirm your licence. They are not published. '
        "You can ask at any time to have your details removed; the questions then go back to not yet approved.</p></div></body></html>")
    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out")
    parser.add_argument("--channel", default="preview")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = parser.parse_args(argv)
    text = sheet(Path(args.root), args.channel)
    Path(args.out).write_text(text, encoding="utf-8")
    print(f"{args.out}: {text.count('class=' + chr(34) + 'q' + chr(34))} questions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
