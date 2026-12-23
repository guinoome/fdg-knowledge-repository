"""Reads the library's text files, checks them, and builds the pack the app downloads.

One Markdown file per item in content/items. Each has a short header between --- lines, then
ordinary Markdown: "## Section", paragraphs, "- " bullets, "1. " steps, tables, "> " notes,
"!> " warnings and "= " formulas. Fenced blocks named example, tool, register or checklist
hold worked examples, calculators, trackers and checklists. content/README.md shows each form.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from pathlib import Path

import expr

FORMAT, FORMAT_VERSION = "fdg-mep-library", 1
KINDS = ("guide", "calculator", "template")
FIELD_TYPES = ("text", "note", "number", "date", "choice")
ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
RESERVED = {"n", "today", "pi", "none"}


class ContentError(ValueError):
    pass


def _split(line: str, least: int, most: int, where: str) -> list[str]:
    parts = [p.strip() for p in line.split("|")]
    if not least <= len(parts) <= most:
        raise ContentError(f"{where}: expected {least} to {most} parts separated by |, found {len(parts)}: {line}")
    return parts + [""] * (most - len(parts))


def _range(text: str, where: str):
    if not text:
        return None, None
    m = re.fullmatch(r"(-?[\d.eE+]+)\.\.(-?[\d.eE+]+)", text)
    if not m:
        raise ContentError(f"{where}: a range looks like 1..100, not {text!r}")
    return float(m[1]), float(m[2])


def _choices(text: str, where: str):
    out = []
    for part in text.split(";"):
        label, eq, value = part.rpartition("=")
        if not eq:
            raise ContentError(f"{where}: a choice looks like Name=1, not {part.strip()!r}")
        out.append({"label": label.strip(), "value": float(value)})
    return out


def _number_input(rest: str, where: str) -> dict:
    name, label, unit, default, rng, help_, when = _split(rest, 4, 7, where)
    lo, hi = _range(rng, where)
    d = {"id": name, "label": label, "unit": unit, "default": float(default)}
    if lo is not None: d |= {"min": lo, "max": hi}
    if help_: d["help"] = help_
    if when: d["when"] = when
    return d


def _output(rest: str, where: str) -> dict:
    name, label, unit, places, formula = _split(rest, 5, 5, where)
    d = {"id": name.rstrip("*"), "label": label, "unit": unit, "places": int(places), "expr": formula}
    if name.endswith("*"): d["headline"] = True
    return d


def _in_order(rows: list[dict], where: str) -> list[dict]:
    """Results may be written in reading order; the pack keeps them in working order."""
    left, done, out = list(rows), set(), []
    names = {r["id"] for r in rows}
    while left:
        ready = next((r for r in left if not (set(re.findall(r"[A-Za-z_]\w*", r["expr"])) & names) - done - {r["id"]}), None)
        if ready is None: raise ContentError(f"{where}: results depend on each other in a circle: {[r['id'] for r in left]}")
        left.remove(ready); done.add(ready["id"]); out.append(ready)
    return out


def parse_tool(part_id: str, lines: list[str], where: str) -> dict:
    t = {"id": part_id, "title": "", "inputs": [], "steps": [], "outputs": [], "alerts": [], "method": [], "assumptions": []}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"): continue
        w = f"{where}: {line[:60]}"
        key, _, rest = line.partition(" ")
        rest = rest.strip()
        if key == "title:": t["title"] = rest
        elif key == "intro:": t["intro"] = rest
        elif key == "in": t["inputs"].append(_number_input(rest, w))
        elif key == "choice":
            name, label, opts, help_, when = _split(rest, 3, 5, w)
            c = _choices(opts, w)
            d = {"id": name, "label": label, "unit": "", "default": c[0]["value"], "choices": c}
            if help_: d["help"] = help_
            if when: d["when"] = when
            t["inputs"].append(d)
        elif key == "let":
            name, _, formula = rest.partition("=")
            t["steps"].append({"id": name.strip(), "expr": formula.strip()})
        elif key == "out": t["outputs"].append(_output(rest, w))
        elif key in ("warn", "stop"):
            cond, text = _split(rest, 2, 2, w)
            t["alerts"].append({"level": key, "when": cond, "text": text})
        elif key == "method:": t["method"].append(rest)
        elif key == "assume:": t["assumptions"].append(rest)
        else: raise ContentError(f"{w}: not understood")
    t["outputs"] = _in_order(t["outputs"], where)
    return t


def parse_register(part_id: str, lines: list[str], where: str) -> dict:
    r = {"id": part_id, "title": "", "book": "Project", "entry": "Entry", "settings": [], "fields": [], "columns": [], "totals": [], "share": ""}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"): continue
        w = f"{where}: {line[:60]}"
        key, _, rest = line.partition(" ")
        rest = rest.strip()
        if key in ("title:", "intro:", "book:", "entry:", "line:"): r[key[:-1]] = rest
        elif key == "share:": r["share"] += ("\n" if r["share"] else "") + rest
        elif key == "set": r["settings"].append(_number_input(rest, w))
        elif key == "field":
            name, label, kind, a, b, help_ = _split(rest, 3, 6, w)
            f = {"id": name.rstrip("!"), "label": label, "type": kind}
            if name.endswith("!"): f["required"] = True
            if kind == "choice": f["choices"] = _choices(a, w)
            elif kind == "number":
                if a: f["default"] = float(a)
                lo, hi = _range(b, w)
                if lo is not None: f |= {"min": lo, "max": hi}
            elif kind == "date" and a == "today": f["default_today"] = True
            if help_: f["help"] = help_
            r["fields"].append(f)
        elif key == "calc": r["columns"].append(_output(rest, w))
        elif key == "total": r["totals"].append(_output(rest, w))
        else: raise ContentError(f"{w}: not understood")
    r["columns"], r["totals"] = _in_order(r["columns"], where), _in_order(r["totals"], where)
    return r


def parse_checklist(part_id: str, lines: list[str], where: str) -> dict:
    c = {"id": part_id, "title": "", "groups": []}
    for raw in lines:
        line = raw.strip()
        if not line: continue
        if line.startswith("title:"): c["title"] = line[6:].strip()
        elif line.startswith("intro:"): c["intro"] = line[6:].strip()
        elif line.startswith("# "): c["groups"].append({"title": line[2:].strip(), "checks": []})
        elif line.startswith("- ") and c["groups"]:
            text, _, detail = line[2:].partition("|")
            item = {"id": f"c{sum(len(g['checks']) for g in c['groups']) + 1}", "text": text.strip()}
            if detail.strip(): item["detail"] = detail.strip()
            c["groups"][-1]["checks"].append(item)
        else: raise ContentError(f"{where}: not understood: {line}")
    return c


def parse_item(text: str, where: str) -> dict:
    text = text.replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not m: raise ContentError(f"{where}: the file must start with a header between --- lines")
    item = {"sources": [], "related": [], "tools": [], "registers": [], "checklists": [], "sections": []}
    for line in m[1].splitlines():
        key, _, val = line.partition(":")
        key, val = key.strip(), val.strip()
        if key == "source":
            sid, loc = _split(val, 2, 2, where)
            item["sources"].append({"source_id": sid, "locator": loc})
        elif key == "related": item["related"] = val.split()
        elif key in ("number", "version"): item[key] = int(val)
        elif key in ("id", "kind", "title", "summary"): item[key] = val
        elif key: raise ContentError(f"{where}: unknown header line {key!r}")
    item["checks"] = []
    blocks: list = []

    def section(title):
        item["sections"].append({"title": title, "blocks": []})
        return item["sections"][-1]["blocks"]

    lines, i = m[2].split("\n"), 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("```"):
            head = line[3:].split(None, 1)
            end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("```")), None)
            if not head or end is None: raise ContentError(f"{where}: unfinished block at line {i + 1}")
            body, name = lines[i + 1:end], head[1].strip() if len(head) > 1 else ""
            if head[0] == "example":
                shown = [b.strip() for b in body if b.strip() and not b.startswith("check:")]
                item["checks"] += [(b[6:].strip(), "\n".join(shown)) for b in body if b.startswith("check:")]
                blocks.append({"type": "example", "title": name, "items": shown})
            elif head[0] == "tool": item["tools"].append(parse_tool(name, body, where))
            elif head[0] == "register": item["registers"].append(parse_register(name, body, where))
            elif head[0] == "checklist": item["checklists"].append(parse_checklist(name, body, where))
            else: raise ContentError(f"{where}: unknown block {head[0]!r}")
            i = end + 1
            continue
        if not line: i += 1; continue
        if line.startswith("## "): blocks = section(line[3:].strip()); i += 1; continue
        if not item["sections"]: blocks = section("")

        def run(test, strip):
            nonlocal i
            got = []
            while i < len(lines) and re.match(test, lines[i]):
                got.append(re.sub(strip, "", lines[i]).strip()); i += 1
            return got

        if line.startswith("- "): blocks.append({"type": "list", "items": run(r"- ", r"^- ")})
        elif re.match(r"\d+\. ", line): blocks.append({"type": "steps", "items": run(r"\d+\. ", r"^\d+\. ")})
        elif line.startswith("= "): blocks.append({"type": "formula", "items": run(r"= ", r"^= ")})
        elif line.startswith("!> "): blocks.append({"type": "warning", "text": " ".join(run(r"!> ", r"^!> "))})
        elif line.startswith("> "): blocks.append({"type": "note", "text": " ".join(run(r"> ", r"^> "))})
        elif line.startswith("|"):
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in run(r"\|", r"^(?!)")]
            rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            blocks.append({"type": "table", "headers": rows[0], "rows": rows[1:]})
        else: blocks.append({"type": "p", "text": " ".join(run(r"(?![-|>=#`]|!>|\d+\. )\S", r"^(?!)"))})
    return item


# ---------------------------------------------------------------- working things out

def parse_functions(raw: dict) -> dict:
    return {k: (v["params"], expr.parse(v["expr"])) for k, v in raw.items()}


def run_tool(tool: dict, inputs: dict, functions: dict) -> tuple[dict, list[str]]:
    ev = expr.Evaluator(functions)
    env = {i["id"]: float(inputs.get(i["id"], i["default"])) for i in tool["inputs"]}
    for s in tool["steps"]: env[s["id"]] = ev.run(expr.parse(s["expr"]), env)
    for o in tool["outputs"]: env[o["id"]] = ev.run(expr.parse(o["expr"]), env)
    on = [a["text"] for a in tool["alerts"] if (lambda v: v == v and v != 0)(ev.run(expr.parse(a["when"]), env))]
    return {o["id"]: env[o["id"]] for o in tool["outputs"]}, on


def run_register(reg: dict, settings: dict, entries: list[dict], functions: dict, today: float):
    ev = expr.Evaluator(functions)
    base = {s["id"]: float(settings.get(s["id"], s["default"])) for s in reg["settings"]} | {"today": today}
    blank = {f["id"]: f.get("default", math.nan) for f in reg["fields"] if f["type"] not in ("text", "note")}
    numeric = list(blank)  # a blank number counts as its default, or as "not filled in" when it has none
    rows = []
    for e in entries:
        env = base | {k: float(e.get(k, blank[k])) for k in numeric}
        for c in reg["columns"]: env[c["id"]] = ev.run(expr.parse(c["expr"]), env)
        rows.append({k: env[k] for k in numeric + [c["id"] for c in reg["columns"]]})
    env = base | {"n": float(len(rows))}
    for k in numeric + [c["id"] for c in reg["columns"]]:
        env["sum_" + k] = float(sum(r[k] for r in rows if r[k] == r[k]))
        env["max_" + k] = max((r[k] for r in rows if r[k] == r[k]), default=math.nan)
        env["min_" + k] = min((r[k] for r in rows if r[k] == r[k]), default=math.nan)
    for t in reg["totals"]: env[t["id"]] = ev.run(expr.parse(t["expr"]), env)
    return rows, {t["id"]: env[t["id"]] for t in reg["totals"]}


def sample_inputs(tool: dict, rng: random.Random, spread: float = 0.25) -> dict:
    """Values near the defaults (always inside the allowed range), and any choice."""
    got = {}
    for i in tool["inputs"]:
        if "choices" in i: got[i["id"]] = rng.choice(i["choices"])["value"]
        else:
            v = i["default"] * rng.uniform(1 - spread, 1 + spread)
            got[i["id"]] = round(min(max(v, i.get("min", -INF)), i.get("max", INF)), 4)
    return got


INF = math.inf


# ---------------------------------------------------------------- loading, checking, building

def load(root: Path) -> dict:
    c = root / "content"
    meta = json.loads((c / "library.json").read_text(encoding="utf-8"))
    items = [parse_item(p.read_text(encoding="utf-8"), p.name) for p in sorted((c / "items").glob("*.md"))]
    return {"meta": meta, "items": items, "sources": json.loads((c / "sources.json").read_text(encoding="utf-8")),
            "functions": json.loads((c / "functions.json").read_text(encoding="utf-8"))}


def _check_parts(item: dict, functions: dict, err) -> None:
    def free(formula, known, what):
        try:
            unknown = expr.names(expr.parse(formula), functions) - known
        except expr.ExprError as e:
            return err(f"{what}: {e}")
        if unknown: err(f"{what}: unknown name {', '.join(sorted(unknown))}")

    def new_id(known, name, what):
        if not ID_RE.match(name) or name in RESERVED or name in expr.ARITY or name in functions: err(f"{what}: {name!r} cannot be used as a name")
        if name in known: err(f"{what}: {name!r} is used twice")
        known.add(name)

    ids = [p["id"] for kind in ("tools", "registers", "checklists") for p in item[kind]]
    if len(ids) != len(set(ids)): err("two parts share an id")
    for p in ids:
        if not SLUG_RE.match(p): err(f"bad part id {p!r}")
    for t in item["tools"]:
        w, known = t["id"], set()
        if not (t["title"] and t["inputs"] and t["outputs"] and t["method"]): err(f"{w}: needs a title, inputs, outputs and a method")
        for i in t["inputs"]:
            new_id(known, i["id"], w)
            if "min" in i and not i["min"] <= i["default"] <= i["max"]: err(f"{w}: {i['id']} starts outside its range")
            if "choices" not in i and "min" not in i: err(f"{w}: {i['id']} needs a range")
        for i in t["inputs"]:
            if "when" in i: free(i["when"], known, w)
        for s in t["steps"]: free(s["expr"], known, w); new_id(known, s["id"], w)
        for o in t["outputs"]: free(o["expr"], known, w); new_id(known, o["id"], w)
        for a in t["alerts"]: free(a["when"], known, w)
        if not any(o.get("headline") for o in t["outputs"]): err(f"{w}: mark the main result with *")
    for r in item["registers"]:
        w, base = r["id"], {"today"}
        for s in r["settings"]: new_id(base, s["id"], w)
        known = set(base)
        for f in r["fields"]:
            if f["type"] not in FIELD_TYPES: err(f"{w}: unknown field type {f['type']}")
            new_id(known, f["id"], w)
        texts = {f["id"] for f in r["fields"] if f["type"] in ("text", "note")}
        for c in r["columns"]: free(c["expr"], known - texts, w); new_id(known, c["id"], w)
        nums = known - texts - base
        total = base | {"n"} | {p + k for k in nums for p in ("sum_", "max_", "min_")}
        for t in r["totals"]: free(t["expr"], total, w); new_id(total, t["id"], w)
        for ref in re.findall(r"\{(\w+)\}", r.get("line", "") + r["share"]):
            if ref not in known: err(f"{w}: {{{ref}}} is not a field")
        if not (r["title"] and r["fields"] and r["fields"][0].get("required")): err(f"{w}: needs a title and a required first field")
    for c in item["checklists"]:
        if not c["title"] or not c["groups"] or any(not g["checks"] for g in c["groups"]): err(f"{c['id']}: empty checklist or group")


def validate(lib: dict) -> list[str]:
    errors: list[str] = []
    try:
        functions = parse_functions(lib["functions"])
        for k, (params, tree) in functions.items():
            extra = expr.names(tree, functions) - set(params)
            if extra: errors.append(f"function {k}: unknown {extra}")
    except expr.ExprError as e:
        return [f"functions: {e}"]
    source_ids = [s["id"] for s in lib["sources"]]
    if len(source_ids) != len(set(source_ids)): errors.append("two sources share an id")
    for s in lib["sources"]:
        if not s.get("url", "https://").startswith("https://"): errors.append(f"{s['id']}: the link must be https")
        for k in ("title", "issuer", "edition", "use"):
            if not s.get(k): errors.append(f"{s['id']}: missing {k}")
    ids = [i.get("id") for i in lib["items"]]
    numbers = [i.get("number") for i in lib["items"]]
    if len(ids) != len(set(ids)) or len(numbers) != len(set(numbers)): errors.append("two items share an id or number")
    for item in lib["items"]:
        name = item.get("id", "?")
        err = lambda m, name=name: errors.append(f"{name}: {m}")  # noqa: E731
        for k in ("id", "kind", "title", "summary", "number", "version"):
            if not item.get(k): err(f"missing {k}")
        if item.get("kind") not in KINDS: err(f"unknown kind {item.get('kind')}")
        if not SLUG_RE.match(name): err("bad id")
        if not item["sources"]: err("no source")
        for s in item["sources"]:
            if s["source_id"] not in source_ids: err(f"unknown source {s['source_id']}")
        for r in item["related"]:
            if r not in ids or r == name: err(f"unknown related item {r}")
        if item["kind"] == "guide" and len(item["sections"]) < 5: err("a guide needs at least five sections")
        if item["kind"] != "guide" and not (item["tools"] or item["registers"] or item["checklists"]): err("nothing to use in it")
        for s in item["sections"]:
            if not s["blocks"]: err(f"empty section {s['title']}")
            for b in s["blocks"]:
                if b["type"] == "table" and any(len(r) != len(b["headers"]) for r in b["rows"]): err(f"uneven table in {s['title']}")
        for check, shown in item["checks"]:
            formula, _, stated = check.rpartition("=")
            stated = stated.strip()
            if stated not in shown: err(f"example does not show {stated}: {check}")
            try:
                got = expr.Evaluator(functions).run(expr.parse(formula), {})
            except expr.ExprError as e:
                err(f"example check: {e}")
                continue
            want = float(stated.replace(",", ""))
            places = len(stated.partition(".")[2])
            if not abs(got - want) <= 0.5 * 10 ** -places * 1.0001: err(f"example says {stated}, but {formula.strip()} is {got:.6g}")
        if any(b["type"] == "example" for s in item["sections"] for b in s["blocks"]) and not item["checks"]: err("an example has no check: line")
        _check_parts(item, functions, err)
    return errors


def canonical(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=False) + "\n").encode("utf-8")


def _clean(v: float):
    return float(f"{v:.10g}") if math.isfinite(v) else None


def build(lib: dict) -> dict:
    """The pack. Every tool carries three solved cases the phone must reproduce before it accepts the pack."""
    functions, rng = parse_functions(lib["functions"]), random.Random(lib["meta"]["pack_version"])
    items = []
    for item in sorted(lib["items"], key=lambda i: i["number"]):
        out = {k: v for k, v in item.items() if k != "checks" and v not in ([], "")}
        if item["tools"]:
            out["tools"] = []
            for t in item["tools"]:
                cases = []
                for inputs in ({i["id"]: i["default"] for i in t["inputs"]}, sample_inputs(t, rng), sample_inputs(t, rng)):
                    results, _ = run_tool(t, inputs, functions)
                    cases.append({"inputs": inputs, "results": {k: _clean(v) for k, v in results.items()}})
                out["tools"].append({k: v for k, v in t.items() if v not in ([], "")} | {"cases": cases})
        items.append(out)
    used = {s["source_id"] for i in lib["items"] for s in i["sources"]}
    m = lib["meta"]
    return {"format": FORMAT, "format_version": FORMAT_VERSION, "pack_version": m["pack_version"], "released_at": m["released_at"],
            "min_app_version_code": m["min_app_version_code"], "title": m["title"], "notice": m["notice"], "disclaimer": m["disclaimer"],
            "functions": lib["functions"], "sources": [s for s in lib["sources"] if s["id"] in used], "items": items}


def manifest_for(pack: dict, data: bytes) -> dict:
    return {"format": FORMAT, "format_version": FORMAT_VERSION, "pack_version": pack["pack_version"], "released_at": pack["released_at"],
            "min_app_version_code": pack["min_app_version_code"], "pack_file": f"library-v{pack['pack_version']}.json",
            "sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data), "item_count": len(pack["items"])}
