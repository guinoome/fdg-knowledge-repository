"""Content library for the FEIS Master Plumber Reviewer.

Standard library only. Loads the authored content under content/, merges file
defaults into each question, validates every governance rule, recomputes
calculation answers, and builds the denormalized content pack that the Android
app imports.

Content is data: nothing in a content file is ever executed. Calculation checks
name a function from the fixed CHECK_FUNCTIONS table and supply numbers only.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

FORMAT_NAME = "feis-mpr-pack"
FORMAT_VERSION = 1

TOPIC_PREFIX = {"arithmetic": "ARI", "code": "CODE", "design_installation": "SDI", "practical": "PRP"}
ID_RE = re.compile(r"^MP-(ARI|CODE|SDI|PRP)-(\d{4})$")
SET_ID_RE = re.compile(r"^SET-[A-Z0-9-]{2,40}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

DIFFICULTIES = {"basic", "intermediate", "advanced"}
CLASSIFICATIONS = {"law_or_regulation", "definition", "code_requirement", "calculation", "practical_scenario", "conceptual"}
PROVENANCE = {"original", "adapted_from_public_source", "candidate_from_secondary_notes"}
REVIEW_STATUSES = ["draft", "ai_checked", "technically_reviewed", "code_checked", "approved", "rejected"]
HUMAN_REVIEW_STATUSES = {"technically_reviewed", "code_checked", "approved"}
SOURCE_TYPES = {"law", "regulation", "code", "official_standard", "textbook", "secondary_notes"}
SOURCE_VERIFICATION = {"verified_primary", "verified_secondary", "not_obtained", "locator_only"}
CITABLE_FOR_RELEASE = {"verified_primary", "verified_secondary"}
QUOTE_REQUIRED_SOURCE_TYPES = {"law", "regulation", "code"}

CHANNEL_STATUSES = {
    # The release channel ships only questions a qualified human has approved.
    "release": {"approved"},
    # The preview channel also ships AI-checked items, and the app labels them.
    "preview": {"ai_checked", "technically_reviewed", "code_checked", "approved"},
}

# Phrases that would misrepresent provenance or endorsement. Matched case-insensitively
# in every learner-facing text field.
FORBIDDEN_PHRASES = [
    "past board", "actual board", "board exam question", "leaked", "prc-approved",
    "prc approved", "approved by the prc", "endorsed by the prc", "prc-endorsed", "official prc question",
]
AI_ACTOR_MARKERS = ("claude", "ai assistant", "gpt", "llm")
MAX_TEXT = {"question_text": 1200, "explanation": 3000, "option": 400, "quote": 1200}


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def error(self, where: str, msg: str) -> None:
        self.errors.append(f"{where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warnings.append(f"{where}: {msg}")

    @property
    def ok(self) -> bool:
        return not self.errors


# ---------------------------------------------------------------- loading

def read_json(path: Path):
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


@dataclass
class Content:
    root: Path
    topics_doc: dict
    sources: list[dict]
    questions: list[dict]          # merged, each carries "_file"
    sets_doc: dict
    release: dict


def load_content(root: Path) -> Content:
    content = root / "content"
    topics_doc = read_json(content / "topics.json")
    sources = read_json(content / "sources" / "sources.json")["sources"]
    questions: list[dict] = []
    qdir = content / "questions"
    for path in sorted(qdir.rglob("*.json")):
        doc = read_json(path)
        defaults = doc.get("defaults", {})
        for raw in doc.get("questions", []):
            merged = dict(defaults)
            merged.update(raw)
            merged["_file"] = path.relative_to(root).as_posix()
            questions.append(merged)
    sets_doc = read_json(content / "sets" / "sets.json")
    release = read_json(content / "release.json")
    return Content(root, topics_doc, sources, questions, sets_doc, release)


# ---------------------------------------------------------------- calculation checks

def _num(inputs: dict, key: str) -> float:
    value = inputs[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"input '{key}' must be a finite number")
    return float(value)


def _compound(principal: float, rate_pct: float, n: float, years: float) -> float:
    """Compound growth, one period at a time."""
    if not 0 < n * years <= 1200:
        raise ValueError("too many compounding periods")
    for _ in range(round(n * years)):
        principal += principal * rate_pct / 100.0 / n
    return principal


CHECK_FUNCTIONS = {
    "convert": lambda i: _num(i, "value") * _num(i, "factor"),
    "box_volume_L": lambda i: _num(i, "L_m") * _num(i, "W_m") * _num(i, "H_m") * 1000.0,
    "cylinder_volume_m3": lambda i: math.pi * (_num(i, "d_m") / 2.0) ** 2 * _num(i, "h_m"),
    "hydrostatic_kPa": lambda i: _num(i, "rho") * _num(i, "g") * _num(i, "h_m") / 1000.0,
    "pipe_flow_Ls": lambda i: math.pi / 4.0 * _num(i, "d_m") ** 2 * _num(i, "v_ms") * 1000.0,
    "continuity_v2": lambda i: _num(i, "v1_ms") * (_num(i, "d1") / _num(i, "d2")) ** 2,
    "pressure_head_m": lambda i: _num(i, "p_kPa") * 1000.0 / (_num(i, "rho") * _num(i, "g")),
    "hydraulic_power_kW": lambda i: _num(i, "p_kPa") * _num(i, "Q_Ls") / 1000.0,
    "input_power_kW": lambda i: _num(i, "P_out_kW") / _num(i, "efficiency"),
    "fill_time_h": lambda i: _num(i, "V_L") / _num(i, "Q_Ls") / 3600.0,
    "slope_drop_mm": lambda i: _num(i, "run_m") * _num(i, "slope_pct") / 100.0 * 1000.0,
    # Used by the generated questions (scripts/question_templates.py). Written separately from
    # the templates on purpose, so that a slip in either one shows up as a mismatch.
    "sphere_volume_m3": lambda i: math.pi * _num(i, "d_m") ** 3 / 6.0,
    "cone_volume_m3": lambda i: math.pi * _num(i, "d_m") ** 2 * _num(i, "h_m") / 12.0,
    "box_depth_m": lambda i: _num(i, "V_L") / (1000.0 * _num(i, "L_m") * _num(i, "W_m")),
    "box_length_m": lambda i: _num(i, "V_m3") / _num(i, "W_m") / _num(i, "D_m"),
    "simple_interest": lambda i: _num(i, "P") * _num(i, "rate_pct") * _num(i, "months") / 1200.0,
    "compound_amount": lambda i: _compound(_num(i, "P"), _num(i, "rate_pct"), _num(i, "n"), _num(i, "years")),
    "straight_line": lambda i: (_num(i, "cost") - _num(i, "salvage")) / _num(i, "life"),
    "book_value": lambda i: _num(i, "salvage") + (_num(i, "cost") - _num(i, "salvage")) * (1.0 - _num(i, "years") / _num(i, "life")),
    "offset_travel_mm": lambda i: _num(i, "set_mm") / math.cos(math.radians(90.0 - _num(i, "angle_deg"))),
    "hypotenuse": lambda i: math.sqrt(_num(i, "a") ** 2 + _num(i, "b") ** 2),
    "thermal_expansion_mm": lambda i: 1000.0 * _num(i, "L_m") * _num(i, "dT") * _num(i, "alpha"),
    "pipe_velocity_ms": lambda i: _num(i, "Q_Ls") / 1000.0 / (math.pi * (_num(i, "d_m") / 2.0) ** 2),
    "static_pressure_kPa": lambda i: (_num(i, "level_m") - _num(i, "outlet_m")) * _num(i, "rho") * _num(i, "g") / 1000.0,
    "base_pressure_kPa": lambda i: _num(i, "need_kPa") + _num(i, "loss_kPa") + _num(i, "h_m") * _num(i, "rho") * _num(i, "g") / 1000.0,
    "tank_demand_m3": lambda i: _num(i, "persons") * _num(i, "days") * _num(i, "lpcd") / 1000.0,
    "invert_down_m": lambda i: _num(i, "up_m") - _num(i, "run_m") * _num(i, "slope_pct") / 100.0,
    "roof_runoff_Ls": lambda i: _num(i, "area_m2") * (_num(i, "rain_mm_h") / 1000.0) / 3600.0 * 1000.0,
    "heat_MJ": lambda i: _num(i, "m_kg") * _num(i, "c") * _num(i, "dT") / 1.0e6,
    "heat_time_h": lambda i: _num(i, "m_kg") * _num(i, "c") * _num(i, "dT") / (3.6e6 * _num(i, "P_kW")),
    "pump_power_kW": lambda i: _num(i, "Q_Ls") / 1000.0 * _num(i, "H_m") * _num(i, "rho") * _num(i, "g") / 1000.0 / _num(i, "eff"),
    "fill_time_two_h": lambda i: 1.0 / (3600.0 * _num(i, "Q1_Ls") / _num(i, "V_L") + 3600.0 * _num(i, "Q2_Ls") / _num(i, "V_L")),
    "leak_volume_m3": lambda i: _num(i, "rate_L_min") * 1.44 * _num(i, "days"),
    "pipe_lengths": lambda i: -((-round(_num(i, "total_m") * (100.0 + _num(i, "waste_pct")), 6)) // (100.0 * _num(i, "stock_m"))),
    "job_estimate": lambda i: _num(i, "materials") * (100.0 + _num(i, "labor_pct")) * (100.0 + _num(i, "contingency_pct")) / 1.0e4,
    "slope_pct": lambda i: _num(i, "fall_mm") / (10.0 * _num(i, "run_m")),
}

NUMBER_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")
OPTION_REL_TOL = 0.006      # displayed answers are rounded to about 3 significant figures
DISTRACTOR_MIN_REL_GAP = 0.02


def first_number(text: str):
    m = NUMBER_RE.search(text)
    if not m:
        return None
    return float(m.group(0).replace(",", ""))


def rel_diff(a: float, b: float) -> float:
    if a == b:
        return 0.0
    return abs(a - b) / max(abs(a), abs(b))


def recalc(questions: list[dict], report: Report) -> int:
    """Recompute every calculation check. Returns the number of checks run."""
    count = 0
    for q in questions:
        chk = q.get("check")
        if chk is None:
            continue
        where = q.get("id", "?")
        fn = CHECK_FUNCTIONS.get(chk.get("fn"))
        if fn is None:
            report.error(where, f"check.fn '{chk.get('fn')}' is not a known check function")
            continue
        try:
            computed = fn(chk.get("inputs", {}))
        except (KeyError, ValueError, ZeroDivisionError) as exc:
            report.error(where, f"check could not run: {exc}")
            continue
        count += 1
        expected = chk.get("expected")
        tol = chk.get("rel_tol", 0.001)
        if not isinstance(expected, (int, float)) or rel_diff(computed, float(expected)) > tol:
            report.error(where, f"check expected {expected} but recomputed {computed:.6g} (rel_tol {tol})")
        options = {o.get("key"): o.get("text", "") for o in q.get("options", [])}
        shown = first_number(options.get(q.get("correct_option"), ""))
        if shown is None or rel_diff(computed, shown) > OPTION_REL_TOL:
            report.error(where, f"correct option shows {shown}, recomputed answer is {computed:.6g}")
        for key, text in options.items():
            if key == q.get("correct_option"):
                continue
            value = first_number(text)
            if value is not None and rel_diff(computed, value) < DISTRACTOR_MIN_REL_GAP:
                report.error(where, f"distractor {key} ({value}) is within {DISTRACTOR_MIN_REL_GAP:.0%} of the answer")
    return count


# ---------------------------------------------------------------- validation

def _is_date(value) -> bool:
    if not isinstance(value, str) or not DATE_RE.match(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _nonempty_str(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _text_fields(q: dict):
    yield "question_text", q.get("question_text", "")
    yield "explanation", q.get("explanation", "")
    for o in q.get("options", []) or []:
        yield f"option {o.get('key')}", o.get("text", "")
    for k, v in (q.get("distractor_notes") or {}).items():
        yield f"distractor_notes.{k}", v
    for i, s in enumerate(q.get("solution_steps") or []):
        yield f"solution_steps[{i}]", s


def _is_ai_actor(name: str) -> bool:
    lowered = (name or "").lower()
    return any(marker in lowered for marker in AI_ACTOR_MARKERS)


def validate_topics(doc: dict, report: Report) -> dict:
    topics = {}
    total = 0
    for t in doc.get("topics", []):
        tid = t.get("id")
        where = f"topic {tid}"
        if tid not in TOPIC_PREFIX:
            report.error(where, "unknown topic id")
            continue
        if tid in topics:
            report.error(where, "duplicate topic id")
        for key in ("code", "title", "description"):
            if not _nonempty_str(t.get(key)):
                report.error(where, f"missing {key}")
        weight = t.get("official_weight_percent")
        if not isinstance(weight, (int, float)) or isinstance(weight, bool) or weight < 0:
            report.error(where, "official_weight_percent must be a non-negative number")
        else:
            total += weight
        subs = t.get("subtopics")
        if not isinstance(subs, list) or not subs or not all(
            isinstance(x, dict) and _nonempty_str(x.get("id")) and _nonempty_str(x.get("title")) for x in subs
        ):
            report.error(where, "subtopics must be a non-empty list of {id, title}")
        topics[tid] = t
    if abs(total - 100) > 1e-9:
        report.error("topics.json", f"topic weights sum to {total}, expected 100")
    for key in ("weights_source_id", "weights_source_locator", "weights_note"):
        if not _nonempty_str(doc.get(key)):
            report.error("topics.json", f"missing {key}")
    return topics


def validate_sources(sources: list[dict], report: Report) -> dict:
    by_id = {}
    for s in sources:
        sid = s.get("id")
        where = f"source {sid}"
        if not _nonempty_str(sid):
            report.error("sources.json", "source without id")
            continue
        if sid in by_id:
            report.error(where, "duplicate source id")
        if s.get("source_type") not in SOURCE_TYPES:
            report.error(where, f"source_type must be one of {sorted(SOURCE_TYPES)}")
        if s.get("verification_status") not in SOURCE_VERIFICATION:
            report.error(where, f"verification_status must be one of {sorted(SOURCE_VERIFICATION)}")
        for key in ("title", "issuer", "edition", "copyright", "verification_note"):
            if not _nonempty_str(s.get(key)):
                report.error(where, f"missing {key}")
        if not _is_date(s.get("accessed_at")):
            report.error(where, "accessed_at must be an ISO date")
        url = s.get("url")
        if url is not None and not (isinstance(url, str) and url.startswith("https://")):
            report.error(where, "url must be null or an https:// URL")
        if s.get("verification_status") in CITABLE_FOR_RELEASE and url is None:
            report.error(where, "a verified source needs a public https URL so learners can check it")
        by_id[sid] = s
    return by_id


def validate_question(q: dict, sources: dict, topics: dict, report: Report) -> None:
    qid = q.get("id")
    where = f"{qid} ({q.get('_file')})"
    m = ID_RE.match(qid or "")
    if not m:
        report.error(where, "id must match MP-<ARI|CODE|SDI|PRP>-NNNN")
    topic = q.get("topic_id")
    if topic not in topics:
        report.error(where, f"unknown topic_id '{topic}'")
    elif m and TOPIC_PREFIX[topic] != m.group(1):
        report.error(where, f"id prefix {m.group(1)} does not match topic {topic}")

    status = q.get("review_status")
    if status not in REVIEW_STATUSES:
        report.error(where, f"review_status must be one of {REVIEW_STATUSES}")
    if q.get("difficulty") not in DIFFICULTIES:
        report.error(where, f"difficulty must be one of {sorted(DIFFICULTIES)}")
    if q.get("classification") not in CLASSIFICATIONS:
        report.error(where, f"classification must be one of {sorted(CLASSIFICATIONS)}")
    if q.get("provenance_note") not in PROVENANCE:
        report.error(where, f"provenance_note must be one of {sorted(PROVENANCE)}")
    if not _nonempty_str(q.get("provenance_label")):
        report.error(where, "missing provenance_label")
    version = q.get("content_version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        report.error(where, "content_version must be an integer >= 1")
    if topic in topics and q.get("subtopic") not in {x.get("id") for x in topics[topic].get("subtopics") or []}:
        report.error(where, f"subtopic '{q.get('subtopic')}' is not listed under topic {topic}")
    tags = q.get("tags")
    if not isinstance(tags, list) or not tags or not all(_nonempty_str(t) for t in tags):
        report.error(where, "tags must be a non-empty list of strings")

    text = q.get("question_text")
    if not _nonempty_str(text):
        report.error(where, "missing question_text")
    elif len(text) > MAX_TEXT["question_text"]:
        report.error(where, "question_text too long")
    expl = q.get("explanation")
    if not _nonempty_str(expl):
        report.error(where, "missing explanation")
    elif len(expl) > MAX_TEXT["explanation"]:
        report.error(where, "explanation too long")

    options = q.get("options")
    keys: list[str] = []
    if not isinstance(options, list) or not 2 <= len(options) <= 6:
        report.error(where, "options must be a list of 2 to 6 entries")
        options = []
    texts = set()
    for o in options:
        key = o.get("key") if isinstance(o, dict) else None
        if key not in list("ABCDEF"):
            report.error(where, f"option key '{key}' must be A-F")
            continue
        if key in keys:
            report.error(where, f"duplicate option key {key}")
        keys.append(key)
        otext = o.get("text")
        if not _nonempty_str(otext) or len(otext) > MAX_TEXT["option"]:
            report.error(where, f"option {key} text missing or too long")
        elif otext.strip().lower() in texts:
            report.error(where, f"option {key} duplicates another option")
        else:
            texts.add(otext.strip().lower())
    if keys and keys != list("ABCDEF")[: len(keys)]:
        report.error(where, "option keys must run A, B, C... in order")
    if q.get("correct_option") not in keys:
        report.error(where, "correct_option is not one of the option keys")
    notes = q.get("distractor_notes") or {}
    if not isinstance(notes, dict):
        report.error(where, "distractor_notes must be an object")
    else:
        for k, v in notes.items():
            if k not in keys or k == q.get("correct_option"):
                report.error(where, f"distractor_notes key {k} is not a wrong option")
            if not _nonempty_str(v):
                report.error(where, f"distractor_notes.{k} is empty")

    for name, value in _text_fields(q):
        if not isinstance(value, str):
            continue
        lowered = value.lower()
        for phrase in FORBIDDEN_PHRASES:
            if phrase in lowered:
                report.error(where, f"{name} contains the forbidden phrase '{phrase}'")
        if "<script" in lowered or "javascript:" in lowered or any(ord(c) < 32 and c not in "\n\t" for c in value):
            report.error(where, f"{name} contains markup or control characters")

    # Source and provenance
    sid = q.get("source_id")
    src = sources.get(sid)
    if src is None:
        report.error(where, f"source_id '{sid}' is not in sources.json")
    if not _nonempty_str(q.get("source_locator")):
        report.error(where, "missing source_locator")
    for ref in q.get("secondary_refs") or []:
        if ref.get("source_id") not in sources:
            report.error(where, f"secondary_refs cites unknown source {ref.get('source_id')}")
        if not _nonempty_str(ref.get("locator")):
            report.error(where, "secondary_refs entry without locator")
    quote = q.get("source_quote")
    if quote is not None and (not _nonempty_str(quote) or len(quote) > MAX_TEXT["quote"]):
        report.error(where, "source_quote must be a non-empty string within length limits")

    releasable = status in CHANNEL_STATUSES["preview"]
    if releasable:
        if src is not None and src.get("verification_status") not in CITABLE_FOR_RELEASE:
            report.error(where, f"status {status} cites source {sid}, which is {src.get('verification_status')}; keep it in draft")
        if src is not None and src.get("source_type") in QUOTE_REQUIRED_SOURCE_TYPES and quote is None:
            report.error(where, "questions answered from a law, regulation or code must carry the verbatim source_quote")
        if q.get("provenance_note") == "candidate_from_secondary_notes":
            report.error(where, "a candidate from secondary notes cannot leave draft until re-sourced to a primary text")
        if not _is_date(q.get("last_verified_at")):
            report.error(where, "last_verified_at must be an ISO date once past draft")
    trail = q.get("review_trail")
    if not isinstance(trail, list) or not trail:
        report.error(where, "review_trail must be a non-empty list")
        trail = []
    for i, entry in enumerate(trail):
        if not _is_date(entry.get("date")) or not _nonempty_str(entry.get("actor")) or not _nonempty_str(entry.get("action")):
            report.error(where, f"review_trail[{i}] needs date, actor and action")
        if entry.get("action") in HUMAN_REVIEW_STATUSES | {"approved"} and _is_ai_actor(entry.get("actor", "")):
            report.error(where, f"review_trail[{i}]: an AI actor cannot record '{entry.get('action')}'")

    if status in HUMAN_REVIEW_STATUSES:
        reviewer = q.get("reviewer")
        if not isinstance(reviewer, dict) or not _nonempty_str(reviewer.get("name")) or not _nonempty_str(reviewer.get("role")):
            report.error(where, f"status {status} needs a reviewer with name and role")
        elif _is_ai_actor(reviewer.get("name", "")) or _is_ai_actor(reviewer.get("role", "")):
            report.error(where, f"status {status} cannot be set by an AI reviewer")
        if not any(e.get("action") == status and not _is_ai_actor(e.get("actor", "")) for e in trail):
            report.error(where, f"status {status} needs a matching human review_trail entry")
    if status == "approved" and src is not None and src.get("source_type") == "code" and not any(
        e.get("action") == "code_checked" for e in trail
    ):
        report.error(where, "a plumbing-code question needs a code_checked entry before approval")

    # Calculation completeness
    if q.get("classification") == "calculation":
        for key in ("given_data", "solution_steps"):
            value = q.get(key)
            if not isinstance(value, list) or not value or not all(_nonempty_str(x) for x in value):
                report.error(where, f"calculation needs a non-empty {key} list")
        if not _nonempty_str(q.get("formula")):
            report.error(where, "calculation needs a formula")
        if not isinstance(q.get("assumptions"), list):
            report.error(where, "calculation needs an assumptions list (it may be empty)")
        if not isinstance(q.get("check"), dict):
            report.error(where, "calculation needs a machine check so the answer can be recomputed")


def validate_sets(doc: dict, questions_by_id: dict, topics: dict, report: Report) -> None:
    if not _nonempty_str(doc.get("practice_settings_note")):
        report.error("sets.json", "missing practice_settings_note")
    seen = set()
    for s in doc.get("sets", []):
        sid = s.get("id")
        where = f"set {sid}"
        if not SET_ID_RE.match(sid or ""):
            report.error(where, "id must match SET-...")
        if sid in seen:
            report.error(where, "duplicate set id")
        seen.add(sid)
        if s.get("kind") not in {"topic", "mock", "mixed"}:
            report.error(where, "kind must be topic, mock or mixed")
        if not _nonempty_str(s.get("title")):
            report.error(where, "missing title")
        limit = s.get("time_limit_minutes")
        if limit is not None and (not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 600):
            report.error(where, "time_limit_minutes must be null or 1-600")
        for flag in ("shuffle_questions", "shuffle_options"):
            if not isinstance(s.get(flag), bool):
                report.error(where, f"{flag} must be true or false")
        sel = s.get("selection") or {}
        mode = sel.get("mode")
        if mode == "explicit":
            ids = sel.get("question_ids") or []
            if not ids:
                report.error(where, "explicit selection needs question_ids")
            if len(set(ids)) != len(ids):
                report.error(where, "explicit selection repeats a question id")
            for qid in ids:
                if qid not in questions_by_id:
                    report.error(where, f"question {qid} does not exist")
        elif mode == "topics":
            for tid in sel.get("topic_ids") or []:
                if tid not in topics:
                    report.error(where, f"unknown topic {tid}")
            if not sel.get("topic_ids"):
                report.error(where, "topics selection needs topic_ids")
        elif mode != "all":
            report.error(where, "selection.mode must be explicit, topics or all")


def validate_release(doc: dict, report: Report) -> None:
    for key in ("pack_version", "min_app_version_code"):
        value = doc.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            report.error("release.json", f"{key} must be an integer >= 1")
    if not _is_date(doc.get("released_at")):
        report.error("release.json", "released_at must be an ISO date")
    if not _nonempty_str(doc.get("disclaimer")):
        report.error("release.json", "missing disclaimer")


def validate(content: Content) -> Report:
    report = Report()
    topics = validate_topics(content.topics_doc, report)
    sources = validate_sources(content.sources, report)
    by_id: dict[str, dict] = {}
    for q in content.questions:
        qid = q.get("id")
        if qid in by_id:
            report.error(f"{qid}", f"duplicate id in {q.get('_file')} and {by_id[qid].get('_file')}")
        by_id[qid] = q
        validate_question(q, sources, topics, report)
    validate_sets(content.sets_doc, by_id, topics, report)
    validate_release(content.release, report)
    recalc(content.questions, report)
    return report


# ---------------------------------------------------------------- pack building

QUESTION_FIELDS = [
    "id", "topic_id", "subtopic", "tags", "difficulty", "classification", "question_text", "options",
    "correct_option", "explanation", "distractor_notes", "given_data", "assumptions", "formula", "solution_steps",
    "source_id", "source_locator", "source_quote", "secondary_refs", "provenance_note", "provenance_label",
    "review_status", "reviewer", "last_verified_at", "content_version",
]


def denormalize(q: dict, sources: dict) -> dict:
    out = {k: q.get(k) for k in QUESTION_FIELDS}
    out["distractor_notes"] = q.get("distractor_notes") or {}
    for key in ("given_data", "assumptions", "solution_steps", "secondary_refs", "tags"):
        out[key] = q.get(key) or []
    src = sources[q["source_id"]]
    out.update({
        "source_type": src["source_type"],
        "source_title": src["title"],
        "source_edition": src["edition"],
        "source_url": src.get("url"),
        "source_accessed_at": src["accessed_at"],
        "source_verification": src["verification_status"],
    })
    out["secondary_refs"] = [
        {"source_id": r["source_id"], "locator": r["locator"], "source_title": sources[r["source_id"]]["title"]}
        for r in out["secondary_refs"]
    ]
    return out


def build_pack(content: Content, channel: str) -> dict:
    if channel not in CHANNEL_STATUSES:
        raise ValueError(f"unknown channel {channel}")
    sources = {s["id"]: s for s in content.sources}
    allowed = CHANNEL_STATUSES[channel]
    included = [q for q in content.questions if q.get("review_status") in allowed]
    included.sort(key=lambda q: q["id"])
    included_ids = {q["id"] for q in included}
    used_sources = sorted({q["source_id"] for q in included} | {
        r["source_id"] for q in included for r in (q.get("secondary_refs") or [])
    })
    sets = []
    for s in content.sets_doc["sets"]:
        sel = s["selection"]
        if sel["mode"] == "explicit":
            missing = [qid for qid in sel["question_ids"] if qid not in included_ids]
            if missing:
                continue  # a mock set ships only when every item in it is in this channel
        sets.append(s)
    topics = content.topics_doc["topics"]
    by_topic = {t["id"]: 0 for t in topics}
    by_difficulty: dict[str, int] = {}
    by_status: dict[str, int] = {}
    for q in included:
        by_topic[q["topic_id"]] += 1
        by_difficulty[q["difficulty"]] = by_difficulty.get(q["difficulty"], 0) + 1
        by_status[q["review_status"]] = by_status.get(q["review_status"], 0) + 1
    return {
        "format": FORMAT_NAME,
        "format_version": FORMAT_VERSION,
        "channel": channel,
        "pack_version": content.release["pack_version"],
        "released_at": content.release["released_at"],
        "min_app_version_code": content.release["min_app_version_code"],
        "disclaimer": content.release["disclaimer"],
        "preview_notice": content.release.get("preview_notice") if channel == "preview" else None,
        "topics_weights_source": {
            "source_id": content.topics_doc.get("weights_source_id"),
            "locator": content.topics_doc.get("weights_source_locator"),
            "note": content.topics_doc.get("weights_note"),
        },
        "practice_settings_note": content.sets_doc["practice_settings_note"],
        "topics": topics,
        "sources": [{k: sources[sid].get(k) for k in (
            "id", "source_type", "title", "issuer", "edition", "url", "accessed_at", "copyright",
            "verification_status", "verification_note")} for sid in used_sources],
        "questions": [denormalize(q, sources) for q in included],
        "sets": sets,
        "stats": {
            "question_count": len(included),
            "by_topic": by_topic,
            "by_difficulty": dict(sorted(by_difficulty.items())),
            "by_review_status": dict(sorted(by_status.items())),
        },
    }


def canonical_bytes(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=False) + "\n").encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
