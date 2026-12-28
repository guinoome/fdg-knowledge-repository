#!/usr/bin/env python3
"""FBPOIS Pre-Opening Readiness (POR) register tool.

Canonical data = the CSV registers in a project package (see FBPOIS-POR-0001).
This tool never edits them. It:

  validate  <package>                 check IDs, controlled values, links and evidence rules
            [--report QA_Report.md]   also write a Markdown QA report
  dashboard <package> [--out file.md] compute management metrics from the registers
  workbook  <package> <out.xlsx>      build an Excel workbook (one sheet per register,
                                      dropdown validation, live COUNTIF dashboard)
  kit       <package> <out.xlsx>      build the printable contractor pre-punchlist kit
                                      (one checklist sheet per area type + logs)
  app       <package> <out.html>      build the offline single-file checklist/punchlist app
            [--rooms inventory.csv]   ... with the hotel's rooms instead of the sample floors
  rooms     <package> <inventory>     check a room inventory (.csv/.xlsx), print rooms per floor/type
            [--rows DIR]              and write draft turnover / guestroom acceptance register rows
  init      <new> --from <package>    scaffold another project's package under its own code
            --code XX --name NAME     (header-only registers + the generic checklist library)
  import    <package> <backup.json>   turn a pre-punchlist app backup into draft self-inspection and
            --out DIR                 punchlist log rows, photo files and notes (outside the repository)

Standard library only, except `workbook` which needs openpyxl.
Exit code 0 = no errors (warnings allowed), 1 = errors, 2 = usage problem.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import re
import sys
from collections import Counter
from pathlib import Path

# ----------------------------------------------------------------- controlled values (FBPOIS-POR-0001)
STATUSES = [
    "Not Started", "In Progress", "Pending Dependency", "For Inspection", "For Acceptance", "Accepted",
    "On Hold", "Rejected / Rework", "Reported Complete – Evidence Pending", "Not Applicable",
    "Pending Verification", "Not Provided", "To Be Confirmed", "Superseded",
]
EVIDENCE_CLASSES = [
    "Verified fact", "Reported information", "Assumption", "Proposal", "Open question",
    "Not applicable", "Verified complete", "Accepted",
]
RISK_RATINGS = ["Critical", "High", "Medium", "Low", "Unassessed"]
PRIORITIES = ["Critical", "High", "Medium", "Low"]
DATE_BASIS = ["Approved", "Forecast", "Provisional", "Indicative (SRC-001 s7.1)", "Actual", "Not Set"]
GAP_STATUSES = ["Open", "Requested", "Received", "Under Review", "Resolved"]
WORKSTREAMS = ["PGM"] + [f"WS-{i:02d}" for i in range(1, 15)]
YES_NO = ["Yes", "No"]
# pre-punchlist (GS-POM-005-A)
PPC_AREAS = ["GEN", "GRM", "GRB", "COR", "STR", "PUB", "TOI", "KIT", "BOH", "MPR", "HPR", "ELR", "FPR", "ROF", "LFT", "EXT"]
PPC_DISCIPLINES = ["ARCH", "MECH", "PLMB", "ELEC", "FIRE", "ELV", "VT", "HSE", "DOC"]
PPC_METHODS = ["Visual", "Operational", "Measured", "Test record", "Document"]
SIR_STATUSES = ["Draft", "Signed", "Superseded"]
RFPI_STATUSES = ["Submitted", "Returned – Entry Criteria Not Met", "Accepted for Inspection", "Inspected", "Closed"]
PL_CATEGORIES = ["A – Safety/Critical", "B – Functional", "C – Cosmetic/Finishing"]
PL_STATUSES = ["Open", "Rectified – Awaiting Verification", "Verified Closed", "Rejected – Reopened", "Disputed",
               "Deferred – Approved"]
# statuses that claim verification/acceptance progress and therefore need evidence
NEEDS_EVIDENCE = {"For Acceptance", "Accepted", "Not Applicable"}

# register file -> id column, id pattern
REGISTERS = {
    "02_Baseline-and-Gaps/Master_Readiness_Register.csv": ("item_id", r"^GS-(PGM|WS(0[1-9]|1[0-4]))-[A-Z]{3,4}-\d{3}$"),
    "02_Baseline-and-Gaps/Information_Gap_Register.csv": ("gap_id", r"^IG-\d{3}$"),
    "01_Source-Documents/Source_Document_Inventory.csv": ("source_id", r"^SRC-\d{3}$"),
    "01_Source-Documents/Information_Request_List.csv": ("request_id", r"^REQ-\d{3}$"),
    "00_Project-Control/Management_Decision_Log.csv": ("decision_id", r"^MD-\d{3}$"),
    "04_Engineering-and-Commissioning/Utility_Readiness_Register.csv": ("utility_id", r"^UTL-\d{2}$"),
    "04_Engineering-and-Commissioning/MEPF_System_Register.csv": ("system_id", r"^GS-SYS-[A-Z]{3,4}-\d{3}$"),
    "04_Engineering-and-Commissioning/MEPF_Commissioning_Register.csv": ("test_id", r"^IST-[A-Z]{2}-\d{2}$"),
    "07_Compliance-and-Risk/Regulatory_Compliance_Register.csv": ("requirement_id", r"^REG-\d{3}$"),
    "07_Compliance-and-Risk/Master_Risk_and_Issue_Register.csv": ("risk_id", r"^R-\d{3}$"),
    "09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv": ("release_row_id", r"^PKG-[ABCF]-C[1-5]$"),
    "08_Schedule-and-Reporting/Integrated_Master_Timeline.csv": ("activity_id", r"^TL-\d{3}$"),
    "06_Hotel-Operations/Departmental_Readiness_Register.csv": ("dept_item_id", r"^GS-DEP-[A-Z]{2}-\d{2}$"),
    "06_Hotel-Operations/Manpower_and_Training_Matrix.csv": ("row_id", r"^(MP-[A-Z]{2}|TR-[A-Z]{3}-\d{2})$"),
    "03_Construction-and-Turnover/Construction_Turnover_Register.csv": ("area_id", r"^GS-AREA-[A-Z0-9-]+$"),
    "05_Guestrooms-and-Facilities/Guestroom_Acceptance_Register.csv": ("room_area_id", r"^GS-RM-[A-Z0-9-]+$"),
    "09_Phased-Opening-and-Handover/Operational_Handover_Register.csv": ("handover_id", r"^HO-\d{3}$"),
    "09_Phased-Opening-and-Handover/Post_Opening_Deficiency_Register.csv": ("deficiency_id", r"^POD-\d{3}$"),
    "03_Construction-and-Turnover/Pre-Punchlist/Pre_Punchlist_Checklist_Library.csv": ("check_id", r"^PPC-[A-Z]{3}-\d{3}$"),
    "03_Construction-and-Turnover/Pre-Punchlist/Self_Inspection_Log.csv": ("sir_id", r"^SIR-\d{3}$"),
    "03_Construction-and-Turnover/Pre-Punchlist/RFPI_Log.csv": ("rfpi_id", r"^RFPI-\d{3}$"),
    "03_Construction-and-Turnover/Pre-Punchlist/Punchlist_Log.csv": ("punch_id", r"^PL-\d{4}$"),
}
MRR = "02_Baseline-and-Gaps/Master_Readiness_Register.csv"
GAPS = "02_Baseline-and-Gaps/Information_Gap_Register.csv"
SOURCES = "01_Source-Documents/Source_Document_Inventory.csv"
TURNOVER = "03_Construction-and-Turnover/Construction_Turnover_Register.csv"
PPC = "03_Construction-and-Turnover/Pre-Punchlist/Pre_Punchlist_Checklist_Library.csv"
SIR = "03_Construction-and-Turnover/Pre-Punchlist/Self_Inspection_Log.csv"
RFPI = "03_Construction-and-Turnover/Pre-Punchlist/RFPI_Log.csv"
PUNCH = "03_Construction-and-Turnover/Pre-Punchlist/Punchlist_Log.csv"
DECISIONS = "00_Project-Control/Management_Decision_Log.csv"


def decision_made(data: dict, decision_id: str) -> bool:
    """A management decision counts once its log row is no longer Pending and records the decision and who made it."""
    row = next((r for r in data.get(DECISIONS, []) if r.get("decision_id") == decision_id), None)
    return bool(row and row.get("status", "") not in ("", "Pending") and row.get("decision") and row.get("decided_by"))

# columns holding ;-separated references -> register they must resolve in
LINKS = {
    MRR: {"dependency_ids": MRR, "gap_refs": GAPS, "source_refs": SOURCES},
    GAPS: {"affected_register_ids": MRR, "source_refs": SOURCES},
    "01_Source-Documents/Information_Request_List.csv": {"linked_gap_ids": GAPS},
    "00_Project-Control/Management_Decision_Log.csv": {"linked_gap_ids": GAPS, "linked_mrr_ids": MRR},
    "04_Engineering-and-Commissioning/Utility_Readiness_Register.csv": {"mrr_item_id": MRR, "gap_refs": GAPS},
    "04_Engineering-and-Commissioning/MEPF_System_Register.csv": {"mrr_item_id": MRR,
        "integrated_test_ids": "04_Engineering-and-Commissioning/MEPF_Commissioning_Register.csv"},
    "04_Engineering-and-Commissioning/MEPF_Commissioning_Register.csv": {"mrr_item_id": MRR},
    "07_Compliance-and-Risk/Regulatory_Compliance_Register.csv": {"mrr_item_id": MRR},
    "07_Compliance-and-Risk/Master_Risk_and_Issue_Register.csv": {"affected_mrr_ids": MRR},
    "09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv": {"linked_mrr_ids": MRR},
    "08_Schedule-and-Reporting/Integrated_Master_Timeline.csv": {
        "predecessor_ids": "08_Schedule-and-Reporting/Integrated_Master_Timeline.csv",
        "successor_ids": "08_Schedule-and-Reporting/Integrated_Master_Timeline.csv",
        "phase_window": "08_Schedule-and-Reporting/Integrated_Master_Timeline.csv",
        "mrr_item_ids": MRR},
    "06_Hotel-Operations/Departmental_Readiness_Register.csv": {"mrr_item_id": MRR},
    "06_Hotel-Operations/Manpower_and_Training_Matrix.csv": {"mrr_item_id": MRR},
    "03_Construction-and-Turnover/Construction_Turnover_Register.csv": {"mrr_item_id": MRR},
    "05_Guestrooms-and-Facilities/Guestroom_Acceptance_Register.csv": {"mrr_item_id": MRR},
    "09_Phased-Opening-and-Handover/Operational_Handover_Register.csv": {"mrr_item_id": MRR},
    PPC: {"mrr_item_id": MRR},
    SIR: {"area_id": TURNOVER},
    RFPI: {"area_id": TURNOVER, "sir_refs": SIR},
    PUNCH: {"area_id": TURNOVER, "rfpi_ref": RFPI, "check_ref": PPC},
}
# controlled-value columns -> allowed list (applied wherever the column exists)
CONTROLLED = {
    MRR: {"status": STATUSES, "evidence_class": EVIDENCE_CLASSES, "risk_rating": RISK_RATINGS,
          "blocker_candidate": YES_NO, "workstream": WORKSTREAMS, "date_basis": DATE_BASIS},
    GAPS: {"priority": PRIORITIES, "status": GAP_STATUSES, "date_basis": DATE_BASIS},
    "01_Source-Documents/Information_Request_List.csv": {"priority": PRIORITIES},
    "04_Engineering-and-Commissioning/Utility_Readiness_Register.csv": {"status": STATUSES, "risk_rating": RISK_RATINGS, "date_basis": DATE_BASIS},
    "07_Compliance-and-Risk/Master_Risk_and_Issue_Register.csv": {"initial_rating": RISK_RATINGS},
    "08_Schedule-and-Reporting/Integrated_Master_Timeline.csv": {"date_basis": DATE_BASIS, "milestone": YES_NO,
                                                                  "critical_path_candidate": YES_NO},
    "06_Hotel-Operations/Departmental_Readiness_Register.csv": {"status": STATUSES, "date_basis": DATE_BASIS},
    PPC: {"area_type": PPC_AREAS, "discipline": PPC_DISCIPLINES, "method": PPC_METHODS, "hold_point": YES_NO},
    SIR: {"status": SIR_STATUSES},
    RFPI: {"status": RFPI_STATUSES, "docs_complete": YES_NO, "access_confirmed": YES_NO},
    PUNCH: {"category": PL_CATEGORIES, "status": PL_STATUSES, "discipline": PPC_DISCIPLINES, "date_basis": DATE_BASIS},
    # 2026-12-05 (FBPOIS-GAP-0001 POR-10): statuses the POR documents already define, now enforced
    "09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv": {"status": ["Not Assessed", "Satisfied", "Authorized"]},
    "03_Construction-and-Turnover/Construction_Turnover_Register.csv": {"status": STATUSES},
    "05_Guestrooms-and-Facilities/Guestroom_Acceptance_Register.csv": {"status": STATUSES},
    "06_Hotel-Operations/Manpower_and_Training_Matrix.csv": {"status": STATUSES},
}
DATE_COLS = {"planned_start", "target_date", "actual_completion_date", "required_by_date", "planned_finish",
             "expected_availability_date", "actual_availability_date", "date_issued", "raised_date",
             "decision_date", "submission_date", "inspection_date", "test_date", "due_date",
             "last_updated", "assessment_date", "authorization_date", "turnover_date", "handover_date",
             "date_requested", "date_received", "resolved_by_date", "actual_start", "actual_finish", "forecast_finish",
             "review_date", "rectified_date", "verified_date"}
# columns whose dates must carry a basis label (committed vs provisional)
PLAN_DATE_COLS = {"planned_start", "target_date", "required_by_date", "planned_finish",
                  "expected_availability_date", "forecast_finish"}


def split_refs(value: str) -> list[str]:
    return [v.strip() for v in (value or "").split(";") if v.strip()]


# ----------------------------------------------------------------- per-package project settings (POR-0000 §6 reuse)
# A package may carry por_project.json. Without one it is the Grand Summit instance, so existing output is unchanged.
PROJECT_FILE = "por_project.json"
GS_PROJECT = {"code": "GS", "name": "Grand Summit", "risk_method_item": "GS-PGM-GOV-005",
              "residual_defect_decision": "MD-009", "indicative_basis_label": "Indicative (SRC-001 s7.1)",
              "room_turnover_mrr_item": "GS-WS01-CON-002", "room_acceptance_mrr_item": "GS-WS06-RMS-002"}
PROJECT: dict = dict(GS_PROJECT)
_PREFIXED = {  # registers whose IDs carry the project code
    "02_Baseline-and-Gaps/Master_Readiness_Register.csv": r"-(PGM|WS(0[1-9]|1[0-4]))-[A-Z]{3,4}-\d{3}$",
    "04_Engineering-and-Commissioning/MEPF_System_Register.csv": r"-SYS-[A-Z]{3,4}-\d{3}$",
    "06_Hotel-Operations/Departmental_Readiness_Register.csv": r"-DEP-[A-Z]{2}-\d{2}$",
    "03_Construction-and-Turnover/Construction_Turnover_Register.csv": r"-AREA-[A-Z0-9-]+$",
    "05_Guestrooms-and-Facilities/Guestroom_Acceptance_Register.csv": r"-RM-[A-Z0-9-]+$",
}


_NAME_OK = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .\-()&,/]{0,60}")


def project_settings(code: str, name: str | None = None, **over) -> dict:
    """Settings for a project code: Grand Summit's own values for GS, generic defaults otherwise."""
    if not re.fullmatch(r"[A-Z]{2,4}", code or ""):
        raise ValueError(f"project code {code!r} must be 2-4 capital letters")
    if name is not None and not _NAME_OK.fullmatch(name):
        # app_html substitutes name into the HTML template; keep it to plain, label-safe characters
        raise ValueError(f"project name {name!r} must be 1-61 chars of letters, digits, space, and . - ( ) & , /")
    base = dict(GS_PROJECT) if code == "GS" else {
        "code": code, "name": name or code, "risk_method_item": f"{code}-PGM-GOV-005",
        "residual_defect_decision": "MD-009", "indicative_basis_label": "Indicative",
        "room_turnover_mrr_item": "", "room_acceptance_mrr_item": ""}
    if name:
        base["name"] = name
    unknown = set(over) - set(base)
    if unknown:
        raise ValueError(f"unknown project setting(s): {', '.join(sorted(unknown))}")
    base.update(over)
    return base


def configure(pkg: Path) -> dict:
    """Load the package's settings (or Grand Summit's) and apply them to the ID patterns and controlled lists.
    Called for every package read, so settings never leak from one package to the next."""
    import json
    p = Path(pkg) / PROJECT_FILE
    if p.exists():
        raw = json.loads(p.read_text(encoding="utf-8"))
        settings = project_settings(raw.pop("code", ""), raw.pop("name", None), **raw)
    else:
        settings = dict(GS_PROJECT)
    PROJECT.clear()
    PROJECT.update(settings)
    for rel, tail in _PREFIXED.items():
        REGISTERS[rel] = (REGISTERS[rel][0], rf"^{PROJECT['code']}{tail}")
    DATE_BASIS[3] = PROJECT["indicative_basis_label"]  # same list object is referenced by CONTROLLED
    return PROJECT


ROOM_TEMPLATE = "05_Guestrooms-and-Facilities/Room_Inventory_Template.csv"


def init_package(dest: Path, source: Path, code: str, name: str) -> list[str]:
    """Scaffold a new POR instance from an existing package: every register with its header only, the generic
    pre-punchlist checklist library (its links to the source's MRR items blanked, since those items do not exist
    in the new instance), the room inventory template, and por_project.json. Nothing project-specific is copied."""
    import json
    settings = project_settings(code, name)
    source, dest = Path(source), Path(dest)
    if not source.is_dir():
        raise FileNotFoundError(f"source package not found: {source}")
    if dest.exists():
        if not dest.is_dir():
            # a file (or other non-directory) in the way: iterdir() would raise NotADirectoryError,
            # which does not descend from FileExistsError and would escape main's handler as a traceback
            raise FileExistsError(f"{dest} exists and is not a directory")
        if any(dest.iterdir()):
            raise FileExistsError(f"{dest} is not empty")
    written = []
    for rel in list(REGISTERS) + [ROOM_TEMPLATE]:
        src = source / rel
        if not src.exists():
            continue
        with src.open(newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            rows = list(reader) if rel == PPC else []
        if not header:
            continue
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            link = header.index("mrr_item_id") if "mrr_item_id" in header else None
            for r in rows:
                if link is not None and link < len(r):
                    r[link] = ""
                w.writerow(r)
        written.append(rel)
    (dest / PROJECT_FILE).write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    configure(dest)
    return written


def load(pkg: Path) -> dict[str, list[dict]]:
    configure(pkg)
    data = {}
    for rel in REGISTERS:
        p = pkg / rel
        if p.exists():
            with p.open(newline="", encoding="utf-8") as f:
                data[rel] = list(csv.DictReader(f))
    return data


class Result:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


def validate(pkg: Path) -> Result:
    res = Result()
    data = load(pkg)
    for rel in (MRR, GAPS, SOURCES):
        if rel not in data:
            res.err(f"missing mandatory baseline register: {rel}")
    ids: dict[str, set] = {}
    for rel, rows in data.items():
        col, pat = REGISTERS[rel]
        seen = Counter(r.get(col, "") for r in rows)
        for i, n in seen.items():
            if n > 1:
                res.err(f"{rel}: duplicate id {i!r} ({n}x)")
        for r in rows:
            rid = r.get(col, "")
            if not re.match(pat, rid or ""):
                res.err(f"{rel}: id {rid!r} does not match {pat}")
        ids[rel] = set(seen)

    for rel, rows in data.items():
        col = REGISTERS[rel][0]
        for r in rows:
            rid = r.get(col, "?")
            for c, allowed in CONTROLLED.get(rel, {}).items():
                if c in r and r[c] not in allowed:
                    res.err(f"{rel}:{rid}: {c}={r[c]!r} not in controlled list")
            for c, target in LINKS.get(rel, {}).items():
                for ref in split_refs(r.get(c, "")):
                    if target in ids and ref not in ids[target]:
                        res.err(f"{rel}:{rid}: {c} -> {ref!r} not found in {target}")
            for c in DATE_COLS & set(r):
                v = r[c]
                if v:
                    try:
                        dt.date.fromisoformat(v)
                    except ValueError:
                        res.err(f"{rel}:{rid}: {c}={v!r} is not an ISO date (YYYY-MM-DD)")
                    if c in PLAN_DATE_COLS and r.get("date_basis", "Not Set") == "Not Set":
                        res.err(f"{rel}:{rid}: {c} has a date but date_basis is 'Not Set' (label it Approved/Provisional/...)")

    # MRR evidence and accountability rules
    for r in data.get(MRR, []):
        rid, st = r["item_id"], r["status"]
        if st in NEEDS_EVIDENCE and not r.get("evidence_reference"):
            res.err(f"{MRR}:{rid}: status {st!r} requires evidence_reference")
        if st == "Accepted":
            for c in ("approver", "actual_completion_date", "verifier"):
                if not r.get(c):
                    res.err(f"{MRR}:{rid}: Accepted requires {c}")
            if r.get("evidence_class") not in ("Accepted", "Verified complete"):
                res.err(f"{MRR}:{rid}: Accepted status but evidence_class={r.get('evidence_class')!r}")
        if r.get("evidence_class") in ("Verified fact", "Verified complete", "Accepted") and not r.get("evidence_reference"):
            res.err(f"{MRR}:{rid}: evidence_class {r['evidence_class']!r} requires evidence_reference")
        if st == "Superseded" and not r.get("superseded_by"):
            res.err(f"{MRR}:{rid}: Superseded requires superseded_by")
        if r.get("superseded_by") and r["superseded_by"] not in ids.get(MRR, set()):
            res.err(f"{MRR}:{rid}: superseded_by -> {r['superseded_by']!r} not found")
        if rid in split_refs(r.get("dependency_ids", "")):
            res.err(f"{MRR}:{rid}: depends on itself")
        roles = [r.get("responsible_party"), r.get("verifier"), r.get("approver")]
        if all(roles) and len(set(roles)) == 1:
            res.warn(f"{MRR}:{rid}: responsible = verifier = approver ({roles[0]}) - make overlap visible/accepted")
        if r.get("blocker_candidate") == "Yes" and not r.get("gap_refs") and st in ("Not Provided", "To Be Confirmed"):
            res.warn(f"{MRR}:{rid}: blocker with unconfirmed status but no linked information gap")
    # dependency cycles in MRR
    deps = {r["item_id"]: split_refs(r.get("dependency_ids", "")) for r in data.get(MRR, [])}
    state: dict[str, int] = {}

    def visit(n, stack):
        state[n] = 1
        for m in deps.get(n, []):
            if state.get(m) == 1:
                res.err(f"{MRR}: dependency cycle {' -> '.join(stack + [n, m])}")
            elif m in deps and not state.get(m):
                visit(m, stack + [n])
        state[n] = 2

    for n in deps:
        if not state.get(n):
            visit(n, [])
    # workstream coverage
    present = {r["workstream"] for r in data.get(MRR, [])}
    for ws in WORKSTREAMS[1:]:
        if ws not in present:
            res.err(f"{MRR}: workstream {ws} has no readiness items")
    # resolved gaps must cite evidence
    for g in data.get(GAPS, []):
        if g.get("status") == "Resolved" and not (g.get("response_evidence") and g.get("resolution") and g.get("resolved_by_date")):
            res.err(f"{GAPS}:{g['gap_id']}: Resolved requires response_evidence, resolution and resolved_by_date")
    # critical path must not be claimed without logic
    for t in data.get("08_Schedule-and-Reporting/Integrated_Master_Timeline.csv", []):
        if t.get("critical_path") == "Yes" and (not t.get("duration_days") or t.get("calendar") in ("", "Not Set")):
            res.err(f"timeline:{t['activity_id']}: critical_path=Yes without duration and calendar")
    # timeline logic: links symmetric, no cycles, start <= finish, no successor starting before a predecessor
    tl = {t["activity_id"]: t for t in data.get("08_Schedule-and-Reporting/Integrated_Master_Timeline.csv", [])}
    for a, t in tl.items():
        for p in split_refs(t.get("predecessor_ids", "")):
            if p in tl and a not in split_refs(tl[p].get("successor_ids", "")):
                res.err(f"timeline:{a}: predecessor {p} does not list {a} as successor")
        for q in split_refs(t.get("successor_ids", "")):
            if q in tl and a not in split_refs(tl[q].get("predecessor_ids", "")):
                res.err(f"timeline:{a}: successor {q} does not list {a} as predecessor")
            if q in tl and t.get("planned_start") and tl[q].get("planned_start") and tl[q]["planned_start"] < t["planned_start"]:
                res.err(f"timeline:{q}: starts {tl[q]['planned_start']} before predecessor {a} ({t['planned_start']})")
        if t.get("planned_start") and t.get("planned_finish") and t["planned_finish"] < t["planned_start"]:
            res.err(f"timeline:{a}: planned_finish before planned_start")
    seen_tl: dict[str, int] = {}

    def tvisit(n, stack):
        seen_tl[n] = 1
        for m in split_refs(tl[n].get("predecessor_ids", "")):
            if seen_tl.get(m) == 1:
                res.err(f"timeline: dependency cycle {' -> '.join(stack + [n, m])}")
            elif m in tl and not seen_tl.get(m):
                tvisit(m, stack + [n])
        seen_tl[n] = 2

    for n in tl:
        if not seen_tl.get(n):
            tvisit(n, [])
    # risk ratings must follow an adopted method
    method_item = PROJECT["risk_method_item"]
    method_ok = any(r["item_id"] == method_item and r["status"] == "Accepted" for r in data.get(MRR, []))
    for k in data.get("07_Compliance-and-Risk/Master_Risk_and_Issue_Register.csv", []):
        if k.get("initial_rating") not in ("Unassessed", "") and not method_ok:
            res.err(f"risk:{k['risk_id']}: rated {k['initial_rating']!r} before the risk method ({method_item}) is Accepted")
    # package release: authorized rows need evidence and authority
    for p in data.get("09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv", []):
        if p.get("status") in ("Satisfied", "Authorized") and not (p.get("evidence_reference") and p.get("assessed_by")):
            res.err(f"release:{p['release_row_id']}: {p['status']} requires evidence_reference and assessed_by")
        if p.get("status") == "Authorized" and not (p.get("authorized_by") and p.get("authorization_date")):
            res.err(f"release:{p['release_row_id']}: Authorized requires authorized_by and authorization_date")
    _validate_release_order(data, res)
    _validate_specialist_registers(data, res)
    _validate_pre_punchlist(data, res)
    return res


RELEASE = "09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv"
POD = "09_Phased-Opening-and-Handover/Post_Opening_Deficiency_Register.csv"


def _validate_release_order(data: dict, res: Result) -> None:
    """C5 management authorization only after C1-C4 are Satisfied for the same package
    (Opening Authorization Checklist; GS-POM-001 Rev 1 §3). Added 2026-12-05 (POR-10)."""
    by_pkg: dict[str, dict] = {}
    for p in data.get(RELEASE, []):
        by_pkg.setdefault(p.get("package", ""), {})[p.get("condition", "")] = p
    for pkg_name, conds in by_pkg.items():
        c5 = conds.get("C5")
        if c5 and c5.get("status") == "Authorized":
            short = [c for c in ("C1", "C2", "C3", "C4") if (conds.get(c) or {}).get("status") != "Satisfied"]
            if short:
                res.err(f"release:{c5['release_row_id']}: {pkg_name} authorized while {', '.join(short)} not Satisfied")


def _validate_specialist_registers(data: dict, res: Result) -> None:
    """Rules POR-0001 states for every register, not only the MRR (added 2026-12-05, POR-10):
    acceptance claims need evidence, a post-opening deficiency needs the residual-defect process decided, and a
    specialist register and the MRR item it supports should not disagree about acceptance (warning)."""
    mrr_status = {r["item_id"]: r.get("status", "") for r in data.get(MRR, [])}
    linked: dict[str, list] = {}
    for rel, rows in data.items():
        if rel == MRR or not rows or "status" not in rows[0]:
            continue
        idc = REGISTERS[rel][0]
        for r in rows:
            st = r.get("status", "")
            if "evidence_reference" in r and st in NEEDS_EVIDENCE and not r.get("evidence_reference"):
                res.err(f"{rel}:{r.get(idc, '?')}: status {st!r} requires evidence_reference")
            for item in split_refs(r.get("mrr_item_id", "")):
                linked.setdefault(item, []).append((rel, r.get(idc, "?"), st))
                if st == "Accepted" and item in mrr_status and mrr_status[item] != "Accepted":
                    res.warn(f"{rel}:{r.get(idc, '?')}: Accepted, but its MRR item {item} is {mrr_status[item]!r}")
    for item, st in mrr_status.items():
        if st == "Accepted":
            open_rows = [f"{rid} ({s})" for rel, rid, s in linked.get(item, []) if s not in ("Accepted", "Not Applicable", "Superseded", "")
                         and rel not in (SIR, RFPI, PUNCH, RELEASE)]
            if open_rows:
                res.warn(f"{MRR}:{item}: Accepted while linked register rows are not: {', '.join(open_rows[:5])}")
    rdp = PROJECT["residual_defect_decision"]
    if data.get(POD) and not decision_made(data, rdp):
        for r in data[POD]:
            res.err(f"{POD}:{r.get('deficiency_id', '?')}: a post-opening deficiency needs the residual-defect process "
                    f"({rdp}) decided first")


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _validate_pre_punchlist(data: dict, res: Result) -> None:
    """GS-POM-005-A rules: signed self-inspection, entry criteria before inspection, verified close-out."""
    sirs = {r["sir_id"]: r for r in data.get(SIR, [])}
    for sid, r in sirs.items():
        counts = {c: _int(r.get(c)) for c in ("items_total", "items_pass", "items_fail", "items_na", "open_hold_points")}
        for c, v in counts.items():
            if r.get(c, "") != "" and (v is None or v < 0):
                res.err(f"sir:{sid}: {c}={r.get(c)!r} is not a whole number")
        if None not in counts.values() and counts["items_pass"] + counts["items_fail"] + counts["items_na"] != counts["items_total"]:
            res.err(f"sir:{sid}: pass + fail + n/a != items_total")
        if r.get("status") == "Signed":
            for c in ("inspected_by_contractor", "contractor_qaqc_signoff", "inspection_date", "evidence_reference", "items_total"):
                if not r.get(c):
                    res.err(f"sir:{sid}: Signed requires {c}")
    entered = ("Accepted for Inspection", "Inspected", "Closed")
    rfpis = {r["rfpi_id"]: r for r in data.get(RFPI, [])}
    for rid, r in rfpis.items():
        st = r.get("status")
        if st == "Returned – Entry Criteria Not Met" and not r.get("return_reason"):
            res.err(f"rfpi:{rid}: Returned requires return_reason")
        if st in entered:
            refs = split_refs(r.get("sir_refs", ""))
            if not refs:
                res.err(f"rfpi:{rid}: {st} requires a signed self-inspection (sir_refs)")
            for ref in refs:
                s_ = sirs.get(ref)
                if not s_:
                    continue
                if s_.get("status") != "Signed":
                    res.err(f"rfpi:{rid}: {ref} is {s_.get('status')!r}, not Signed (entry criterion E2)")
                if _int(s_.get("items_fail")) != 0 or _int(s_.get("open_hold_points")) != 0:
                    res.err(f"rfpi:{rid}: {ref} has failed checks or open hold points (entry criterion E3)")
                if s_.get("area_id") != r.get("area_id"):
                    res.err(f"rfpi:{rid}: {ref} is for area {s_.get('area_id')!r}, request is for {r.get('area_id')!r}")
            if r.get("docs_complete") != "Yes":
                res.err(f"rfpi:{rid}: {st} requires docs_complete = Yes (entry criterion E10)")
            for c in ("reviewed_by", "review_date"):
                if not r.get(c):
                    res.err(f"rfpi:{rid}: {st} requires {c}")
        if st in ("Inspected", "Closed") and not r.get("inspection_date"):
            res.err(f"rfpi:{rid}: {st} requires inspection_date")
    punch_by_rfpi: dict[str, list] = {}
    for r in data.get(PUNCH, []):
        pid, st = r["punch_id"], r.get("status")
        punch_by_rfpi.setdefault(r.get("rfpi_ref", ""), []).append(r)
        for c in ("rfpi_ref", "area_id", "description", "category", "raised_by", "raised_date"):
            if not r.get(c):
                res.err(f"punch:{pid}: missing {c}")
        parent = rfpis.get(r.get("rfpi_ref", ""))
        if parent and parent.get("status") not in ("Inspected", "Closed"):
            res.err(f"punch:{pid}: raised against {r['rfpi_ref']} which has not been inspected ({parent.get('status')!r})")
        if st in ("Rectified – Awaiting Verification", "Verified Closed"):
            for c in ("rectified_by", "rectified_date"):
                if not r.get(c):
                    res.err(f"punch:{pid}: {st} requires {c}")
        if st == "Verified Closed":
            for c in ("verified_by", "verified_date", "photo_after"):
                if not r.get(c):
                    res.err(f"punch:{pid}: Verified Closed requires {c}")
            if r.get("verified_by") and r.get("verified_by") == r.get("rectified_by"):
                res.err(f"punch:{pid}: verifier cannot be the person who rectified")
        if st == "Deferred – Approved":
            if r.get("category", "").startswith("A"):
                res.err(f"punch:{pid}: category A (Safety/Critical) cannot be deferred")
            rdp = PROJECT["residual_defect_decision"]
            if not decision_made(data, rdp):  # GS-POM-005-A s6: B/C deferral only under the residual-defect process
                res.err(f"punch:{pid}: no item can be deferred until management decides the residual-defect process ({rdp})")
            for c in ("deferral_authority", "deferral_reference"):
                if not r.get(c):
                    res.err(f"punch:{pid}: Deferred – Approved requires {c}")
    for rid, r in rfpis.items():
        if r.get("status") == "Closed":
            still = [p["punch_id"] for p in punch_by_rfpi.get(rid, []) if p.get("status") not in ("Verified Closed", "Deferred – Approved")]
            if still:
                res.err(f"rfpi:{rid}: Closed but punch items still open: {', '.join(still)}")


# ----------------------------------------------------------------- dashboard
GROUPS = {  # dashboard indicator -> MRR workstreams
    "Utility readiness": ["WS-02"], "MEPF commissioning": ["WS-03", "WS-04"],
    "Construction and area turnover": ["WS-01"], "Fire and life safety": ["WS-05"],
    "Guestrooms and facilities": ["WS-06"], "IT / BMS": ["WS-07"], "Departmental readiness": ["WS-08"],
    "Engineering O&M": ["WS-09"], "Manpower and training": ["WS-10"], "Regulatory compliance": ["WS-11"],
    "Procurement": ["WS-12"], "Safety and security": ["WS-13"], "Trials": ["WS-14"], "Program governance": ["PGM"],
}
BANDS = [  # mutually exclusive status bands (no single blended %)
    ("Accepted", {"Accepted"}),
    ("Verified, awaiting acceptance", {"For Acceptance"}),
    ("Reported / for inspection", {"Reported Complete – Evidence Pending", "For Inspection", "Pending Verification"}),
    ("In progress", {"In Progress"}),
    ("Blocked / rework / on hold", {"Pending Dependency", "Rejected / Rework", "On Hold"}),
    ("Not started (no work evidenced)", {"Not Started"}),
    ("Unknown (Not Provided / TBC)", {"Not Provided", "To Be Confirmed"}),
]
EXCLUDED = {"Not Applicable", "Superseded"}


def metrics(pkg: Path, today: dt.date | None = None) -> dict:
    today = today or dt.date.today()
    data = load(pkg)
    mrr = data.get(MRR, [])
    applicable = [r for r in mrr if r["status"] not in EXCLUDED]
    bands = {name: sum(r["status"] in s for r in applicable) for name, s in BANDS}
    open_ = [r for r in applicable if r["status"] != "Accepted"]
    overdue = [r for r in open_ if r.get("target_date") and dt.date.fromisoformat(r["target_date"]) < today]
    groups = {}
    for g, ws in GROUPS.items():
        rows = [r for r in applicable if r["workstream"] in ws]
        groups[g] = (len(rows), sum(r["status"] == "Accepted" for r in rows),
                     sum(r["status"] in ("Not Provided", "To Be Confirmed") for r in rows))
    pkgs = Counter((p["package"], p["status"]) for p in data.get("09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv", []))
    return {
        "as_of": today.isoformat(),
        "total": len(mrr), "applicable": len(applicable), "excluded": len(mrr) - len(applicable),
        "bands": bands, "accepted": bands["Accepted"], "open": len(open_),
        "blockers_open": sum(r["blocker_candidate"] == "Yes" for r in open_),
        "critical_rated_open": sum(r["risk_rating"] == "Critical" for r in open_),
        "high_rated_open": sum(r["risk_rating"] == "High" for r in open_),
        "unassessed_risk": sum(r["risk_rating"] == "Unassessed" for r in open_),
        "overdue": len(overdue), "undated": sum(not r.get("target_date") for r in open_),
        "groups": groups,
        "gaps_open": sum(g["status"] != "Resolved" for g in data.get(GAPS, [])),
        "gaps_critical_open": sum(g["status"] != "Resolved" and g["priority"] == "Critical" for g in data.get(GAPS, [])),
        "decisions_pending": [d for d in data.get("00_Project-Control/Management_Decision_Log.csv", []) if d["status"] == "Pending"],
        "packages": pkgs,
        "dependencies_unresolved": sum(1 for r in open_ for d in split_refs(r.get("dependency_ids", ""))
                                       if any(x["item_id"] == d and x["status"] != "Accepted" for x in mrr)),
    }


def pct(n, d):
    return f"{n}/{d} ({n / d:.0%})" if d else f"{n}/0 (n/a)"


def dashboard_md(pkg: Path, today: dt.date | None = None) -> str:
    m = metrics(pkg, today)
    a = m["applicable"]
    out = [f"# {PROJECT['name']} — Management Readiness Dashboard (computed {m['as_of']})", "",
           "> Generated by `tools/pre-opening-readiness/por_tool.py dashboard` from the CSV registers. Do not edit by hand.",
           "> **This dashboard does not authorize opening.** Percentages state their denominator. Unknown is never counted as done.", "",
           "## Headline", "",
           "| Indicator | Value | Calculation |", "|---|---|---|",
           f"| Applicable readiness requirements | {a} | MRR rows minus Not Applicable/Superseded ({m['excluded']} excluded) |",
           f"| Accepted | {pct(m['accepted'], a)} | status = Accepted / applicable |",
           f"| Open | {m['open']} | applicable minus Accepted |",
           f"| Open opening-blocker candidates | {m['blockers_open']} | blocker_candidate = Yes and not Accepted |",
           f"| Open items rated Critical / High | {m['critical_rated_open']} / {m['high_rated_open']} | risk_rating; {m['unassessed_risk']} open items still Unassessed |",
           f"| Overdue | {m['overdue']} | target_date < as-of date and not Accepted; {m['undated']} open items have no target date |",
           f"| Unresolved dependencies | {m['dependencies_unresolved']} | dependency links to items not yet Accepted |",
           f"| Open information gaps (Critical) | {m['gaps_open']} ({m['gaps_critical_open']}) | Information Gap Register status != Resolved |",
           f"| Management decisions pending | {len(m['decisions_pending'])} | Decision Log status = Pending |", "",
           "## Status bands (applicable items, mutually exclusive)", "", "| Band | Items | Share |", "|---|---|---|"]
    out += [f"| {k} | {v} | {pct(v, a)} |" for k, v in m["bands"].items()]
    out += ["", "## Readiness by area", "", "| Area | Applicable | Accepted | Unknown (Not Provided/TBC) |", "|---|---|---|---|"]
    out += [f"| {g} | {n} | {pct(acc, n)} | {unk} |" for g, (n, acc, unk) in m["groups"].items()]
    out += ["", "## Phased opening packages (5 release conditions each)", "", "| Package | Status counts |", "|---|---|"]
    by_pkg: dict[str, list] = {}
    for (p, s), n in sorted(m["packages"].items()):
        by_pkg.setdefault(p, []).append(f"{s}: {n}")
    out += [f"| {p} | {', '.join(v)} |" for p, v in by_pkg.items()]
    tl = load(pkg).get("08_Schedule-and-Reporting/Integrated_Master_Timeline.csv", [])
    phases = [t for t in tl if t["activity_id"] == t.get("phase_window")]
    if phases:
        out += ["", "## Schedule (indicative windows; critical path not calculated)", "",
                "| Window | Dates (basis) | Activities | Milestones | Critical-path candidates | Not started |", "|---|---|---|---|---|---|"]
        for ph in phases:
            acts = [t for t in tl if t.get("phase_window") == ph["activity_id"] and t is not ph]
            out.append(f"| {ph['activity_id']} {ph['activity_description'][:48]} | {ph['planned_start']} → {ph['planned_finish']} ({ph['date_basis']}) | "
                       f"{len(acts)} | {sum(a['milestone'] == 'Yes' for a in acts)} | {sum(a.get('critical_path_candidate') == 'Yes' for a in acts)} | "
                       f"{sum(a['status'] == 'Not Started' for a in acts)} |")
        undated = [t["activity_id"] for t in tl if not t.get("planned_start")]
        if undated:
            out.append(f"\nUndated activities: {', '.join(undated)}")
    out += ["", "## Decisions required from management", ""]
    out += [f"- **{d['decision_id']}** — {d['decision_required']}" for d in m["decisions_pending"]]
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------- workbook
def workbook(pkg: Path, out: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.utils import get_column_letter

    data = load(pkg)
    wb = Workbook()
    dash = wb.active
    dash.title = "Dashboard"
    lists = wb.create_sheet("Lists")
    named = [("status", STATUSES), ("evidence_class", EVIDENCE_CLASSES), ("risk_rating", RISK_RATINGS),
             ("priority", PRIORITIES), ("date_basis", DATE_BASIS), ("gap_status", GAP_STATUSES),
             ("yes_no", YES_NO), ("workstream", WORKSTREAMS), ("ppc_area", PPC_AREAS), ("discipline", PPC_DISCIPLINES),
             ("method", PPC_METHODS), ("sir_status", SIR_STATUSES), ("rfpi_status", RFPI_STATUSES),
             ("pl_category", PL_CATEGORIES), ("pl_status", PL_STATUSES)]
    by_list = {id(vals): f"L_{name}" for name, vals in named}
    for ci, (name, vals) in enumerate(named, 1):
        L = get_column_letter(ci)
        lists[f"{L}1"] = name
        for ri, v in enumerate(vals, 2):
            lists[f"{L}{ri}"] = v
        wb.defined_names[f"L_{name}"] = __import__("openpyxl").workbook.defined_name.DefinedName(
            f"L_{name}", attr_text=f"Lists!${L}$2:${L}${len(vals) + 1}")
    colmap = {"status": "L_status", "evidence_class": "L_evidence_class", "risk_rating": "L_risk_rating", "initial_rating": "L_risk_rating",
              "priority": "L_priority", "date_basis": "L_date_basis", "blocker_candidate": "L_yes_no", "workstream": "L_workstream"}
    head = Font(bold=True, color="FFFFFF")
    fill = PatternFill("solid", fgColor="1F3A5F")
    sheet_names = {}
    for rel, rows in data.items():
        name = Path(rel).stem.replace("_Register", "").replace("Information_", "Info_")[:31]
        sheet_names[rel] = name
        ws = wb.create_sheet(name)
        with (pkg / rel).open(newline="", encoding="utf-8") as f:
            header = next(csv.reader(f))
        ws.append(header)
        for c in ws[1]:
            c.font, c.fill = head, fill
        for r in rows:
            ws.append([r.get(h, "") for h in header])
        ws.freeze_panes = "B2"
        maxrow = max(len(rows) + 1, 500)
        for ci, h in enumerate(header, 1):
            ws.column_dimensions[get_column_letter(ci)].width = min(max(12, len(h) + 2), 45)
            allowed = CONTROLLED.get(rel, {}).get(h)
            lname = by_list.get(id(allowed)) if allowed is not None else colmap.get(h)
            if lname:
                dv = DataValidation(type="list", formula1=f"={lname}", allow_blank=True, showErrorMessage=True)
                ws.add_data_validation(dv)
                dv.add(f"{get_column_letter(ci)}2:{get_column_letter(ci)}{maxrow}")
    # dashboard formulas (live, derived from the MRR sheet)
    mrr = sheet_names[MRR]
    with (pkg / MRR).open(newline="", encoding="utf-8") as f:
        mh = next(csv.reader(f))
    col = {h: get_column_letter(i + 1) for i, h in enumerate(mh)}
    S = lambda c: f"'{mrr}'!${col[c]}$2:${col[c]}$5000"  # noqa: E731
    dash["A1"] = f"{PROJECT['name']} — Management Readiness Dashboard (live formulas from Master_Readiness)"
    dash["A1"].font = Font(bold=True, size=14)
    dash["A2"] = "Does not authorize opening. Each % shows its denominator. Unknown is never counted as done."
    dash.append([])
    dash.append(["Indicator", "Value", "Calculation"])
    for c in dash[4]:
        c.font, c.fill = head, fill
    excl = f'COUNTIF({S("status")},"Not Applicable")+COUNTIF({S("status")},"Superseded")'
    appl = f'(COUNTA({S("item_id")})-({excl}))'
    rows = [
        ("Applicable readiness requirements", f"={appl}", "MRR rows minus Not Applicable/Superseded"),
        ("Accepted", f'=COUNTIF({S("status")},"Accepted")', "status = Accepted"),
        ("Accepted share", f'=IF({appl}=0,0,COUNTIF({S("status")},"Accepted")/{appl})', "Accepted / applicable"),
        ("Open", f'={appl}-COUNTIF({S("status")},"Accepted")', "applicable - Accepted"),
        ("Open opening-blocker candidates", f'=COUNTIFS({S("blocker_candidate")},"Yes",{S("status")},"<>Accepted",{S("status")},"<>Not Applicable",{S("status")},"<>Superseded")', "blocker_candidate = Yes, not Accepted"),
        ("Open items rated Critical", f'=COUNTIFS({S("risk_rating")},"Critical",{S("status")},"<>Accepted",{S("status")},"<>Not Applicable",{S("status")},"<>Superseded")', "risk_rating = Critical, not Accepted"),
        ("Open items rated High", f'=COUNTIFS({S("risk_rating")},"High",{S("status")},"<>Accepted",{S("status")},"<>Not Applicable",{S("status")},"<>Superseded")', "risk_rating = High, not Accepted"),
        ("Overdue", f'=SUMPRODUCT(({S("target_date")}<>"")*({S("status")}<>"Accepted")*({S("status")}<>"Not Applicable")*({S("status")}<>"Superseded")*(IFERROR(DATEVALUE({S("target_date")}),99999)<TODAY()))', "target_date before today, not Accepted"),
    ]
    for r in rows:
        dash.append(list(r))
    dash["B7"].number_format = "0%"
    dash.append([])
    dash.append(["Status band", "Items", "Share of applicable"])
    for c in dash[dash.max_row]:
        c.font, c.fill = head, fill
    for name, sts in BANDS:
        f = "+".join(f'COUNTIF({S("status")},"{s}")' for s in sorted(sts))
        r = dash.max_row + 1
        dash.append([name, f"={f}", f"=IF($B$5=0,0,B{r}/$B$5)"])
        dash[f"C{r}"].number_format = "0%"
    dash.append([])
    dash.append(["Area", "Applicable", "Accepted", "Unknown (Not Provided/TBC)"])
    for c in dash[dash.max_row]:
        c.font, c.fill = head, fill
    for g, wss in GROUPS.items():
        app = "+".join(f'COUNTIF({S("workstream")},"{w}")-COUNTIFS({S("workstream")},"{w}",{S("status")},"Not Applicable")-COUNTIFS({S("workstream")},"{w}",{S("status")},"Superseded")' for w in wss)
        acc = "+".join(f'COUNTIFS({S("workstream")},"{w}",{S("status")},"Accepted")' for w in wss)
        unk = "+".join(f'COUNTIFS({S("workstream")},"{w}",{S("status")},"Not Provided")+COUNTIFS({S("workstream")},"{w}",{S("status")},"To Be Confirmed")' for w in wss)
        dash.append([g, f"={app}", f"={acc}", f"={unk}"])
    dash.column_dimensions["A"].width = 38
    dash.column_dimensions["B"].width = 14
    dash.column_dimensions["C"].width = 44
    wb.move_sheet("Lists", offset=len(wb.sheetnames))
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


# ----------------------------------------------------------------- contractor pre-punchlist kit
def kit(pkg: Path, out: Path) -> None:
    """Printable Excel kit for GS-POM-005-A, generated from the checklist library and log CSVs."""
    from openpyxl import Workbook
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    data = load(pkg)
    lib = data.get(PPC, [])
    if not lib:
        raise ValueError(f"checklist library missing or empty: {PPC}")
    head, fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F3A5F")
    hold_fill = PatternFill("solid", fgColor="FFF2CC")
    thin = Side(style="thin", color="999999")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    wrap = Alignment(wrap_text=True, vertical="top")
    bold = Font(bold=True)

    def header_row(ws, row, values):
        for ci, v in enumerate(values, 1):
            c = ws.cell(row=row, column=ci, value=v)
            c.font, c.fill, c.alignment, c.border = head, fill, wrap, box

    def landscape(ws, repeat=None):
        ws.page_setup.orientation = "landscape"
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        if repeat:
            ws.print_title_rows = repeat

    wb = Workbook()
    guide = wb.active
    guide.title = "How to use"
    lines = [
        (f"{PROJECT['name']} — Contractor Pre-Punchlist Kit ({PROJECT['code']}-POM-005-A Rev 0)", Font(bold=True, size=14)),
        ("Complete this BEFORE asking the hotel for the initial punchlist inspection. Dates to follow.", bold),
        ("", None),
        ("1. SELF-INSPECT: fill the GEN sheet plus every area-type sheet that applies. Result = Pass / Fail / N/A. Blank counts as not done.", None),
        ("2. CERTIFY: when each sheet shows 'YES - may request', complete the Certificate sheet and sign (QA/QC + PM).", None),
        ("3. REQUEST: complete the RFPI sheet (entry criteria E1-E10) and attach the Documents list.", None),
        ("4. ENTRY CHECK: the hotel's Project Management team accepts or returns the request. Returned = nobody walks the area.", None),
        ("5. INSPECTION: joint walk; every item goes in the Punchlist_Log with category A / B / C.", None),
        ("", None),
        ("Yellow rows are HOLD POINTS. One open hold point or one Fail means you may not request the inspection.", bold),
        ("Acceptance values (tolerances, temperatures, pressures, light levels) come from the approved drawings, specification and "
         "test procedures named in each row, never from this kit.", None),
        ("Master data: the CSV files in 03_Construction-and-Turnover/Pre-Punchlist/. This workbook is generated; print and fill it, "
         "then enter results in the logs.", None),
        ("", None),
        ("Sheet", bold), ("", None),
    ]
    for text, font in lines:
        guide.append([text])
        if font:
            guide.cell(row=guide.max_row, column=1).font = font
    guide.column_dimensions["A"].width = 130
    for r in guide.iter_rows():
        r[0].alignment = Alignment(wrap_text=True)

    lists = wb.create_sheet("Lists")
    for ci, (name, vals) in enumerate([("result", ["Pass", "Fail", "N/A"]), ("yes_no", YES_NO), ("sir_status", SIR_STATUSES),
                                       ("rfpi_status", RFPI_STATUSES), ("pl_category", PL_CATEGORIES),
                                       ("pl_status", PL_STATUSES), ("discipline", PPC_DISCIPLINES),
                                       ("date_basis", DATE_BASIS)], 1):
        L = get_column_letter(ci)
        lists[f"{L}1"] = name
        for ri, v in enumerate(vals, 2):
            lists[f"{L}{ri}"] = v
        wb.defined_names[f"K_{name}"] = __import__("openpyxl").workbook.defined_name.DefinedName(
            f"K_{name}", attr_text=f"Lists!${L}$2:${L}${len(vals) + 1}")

    def dropdown(ws, rng, lname):
        dv = DataValidation(type="list", formula1=f"=K_{lname}", allow_blank=True, showErrorMessage=True)
        ws.add_data_validation(dv)
        dv.add(rng)

    red = PatternFill("solid", fgColor="F4CCCC")
    green = PatternFill("solid", fgColor="D9EAD3")
    sheet_list = []
    cols = ["Check ID", "Discipline", "Check", "Method", "Hold point", "Evidence required", "Acceptance reference",
            "Result (Pass/Fail/N/A)", "Evidence ref / photo", "Remarks (N/A reason, defect found)", "Re-checked by / date"]
    widths = [13, 11, 60, 11, 8, 32, 30, 12, 22, 30, 16]
    for code in PPC_AREAS:
        rows = [r for r in lib if r["area_type"] == code]
        if not rows:
            continue
        ws = wb.create_sheet(code)
        sheet_list.append((code, rows[0]["area_type_description"], len(rows)))
        ws["A1"] = f"{code} — {rows[0]['area_type_description']}"
        ws["A1"].font = Font(bold=True, size=13)
        ws["A2"] = f"Area ID: {PROJECT['code']}-AREA-____________   Floor/zone: __________   Rooms: ______________________   SIR no.: SIR-____"
        ws["A3"] = f"Checklist {rows[0]['checklist_rev']} · Inspected by (QA/QC): ____________________   Date: ________   Signature: __________"
        first, last = 9, 8 + len(rows)
        R = lambda c: f"${c}${first}:${c}${last}"  # noqa: E731
        summary = [
            ("Checks", f"=ROWS({R('A')})"),
            ("Pass", f'=COUNTIF({R("H")},"Pass")'),
            ("Fail", f'=COUNTIF({R("H")},"Fail")'),
            ("N/A", f'=COUNTIF({R("H")},"N/A")'),
            ("Not done", f'=COUNTBLANK({R("H")})'),
            ("Open hold points", f'=COUNTIFS({R("E")},"Yes",{R("H")},"<>Pass",{R("H")},"<>N/A")'),
        ]
        for i, (label, formula) in enumerate(summary):
            col = get_column_letter(1 + 2 * (i % 3))
            row = 4 + i // 3
            ws[f"{col}{row}"] = label
            ws[f"{col}{row}"].font = bold
            ws[f"{get_column_letter(2 + 2 * (i % 3))}{row}"] = formula
        ws["A6"] = "Ready to request inspection?"
        ws["A6"].font = bold
        ws["C6"] = '=IF(AND(F4=0,D5=0,F5=0),"YES - may request","NO - fix before requesting")'
        ws["C6"].font = Font(bold=True, size=12)
        ws.conditional_formatting.add("C6", CellIsRule(operator="equal", formula=['"YES - may request"'], fill=green))
        ws.conditional_formatting.add("C6", CellIsRule(operator="notEqual", formula=['"YES - may request"'], fill=red))
        header_row(ws, 8, cols)
        for ri, r in enumerate(rows, first):
            vals = [r["check_id"], r["discipline"], r["check_item"], r["method"], r["hold_point"], r["evidence_required"],
                    r["acceptance_reference"], None, None, None, None]
            for ci, v in enumerate(vals, 1):
                c = ws.cell(row=ri, column=ci, value=v)
                c.alignment, c.border = wrap, box
                if r["hold_point"] == "Yes":
                    c.fill = hold_fill
        dropdown(ws, f"H{first}:H{last}", "result")
        ws.conditional_formatting.add(f"H{first}:H{last}", CellIsRule(operator="equal", formula=['"Fail"'], fill=red))
        for ci, wdt in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(ci)].width = wdt
        ws.freeze_panes = f"A{first}"
        landscape(ws, "8:8")

    for code, desc, n in sheet_list:
        guide.append([f"{code} — {desc} ({n} checks)"])
    guide.append(["Certificate · RFPI · Documents · Self_Inspection_Log · RFPI_Log · Punchlist_Log"])

    cert = wb.create_sheet("Certificate")
    cert_rows = [["Contractor Self-Inspection Certificate (one per area)"], [],
                 ["SIR number", "SIR-____"], ["Area ID", f"{PROJECT['code']}-AREA-"], ["Building / floor / zone", ""], ["Rooms included", ""],
                 ["Checklists applied", "GEN + "], ["Checklist revision", "Rev 0"], ["Inspection date(s)", ""], [],
                 ["Checks applied (total)", ""], ["Pass", ""], ["Fail (must be 0)", ""], ["N/A (reason on sheet)", ""],
                 ["Open hold points (must be 0)", ""], ["Internal snags still open (list on RFPI)", ""], [],
                 ["We confirm every applicable check is Pass or justified N/A, no hold point is open, and the evidence is attached and genuine."],
                 [], ["Contractor QA/QC Engineer", "Name / signature / date"], ["Contractor Project Manager", "Name / signature / date"],
                 ["Subcontractor representative(s)", "Name / signature / date"]]
    for r in cert_rows:
        cert.append(r)
    cert["A1"].font = Font(bold=True, size=13)
    cert.column_dimensions["A"].width, cert.column_dimensions["B"].width = 45, 60

    rf = wb.create_sheet("RFPI")
    rf.append([f"Request for Initial Punchlist Inspection — RFPI-____   Area: {PROJECT['code']}-AREA-________   SIR: SIR-____"])
    rf["A1"].font = Font(bold=True, size=13)
    rf.append([])
    header_row(rf, 3, ["#", "Entry criterion (all must be Yes)", "Yes / No", "Reference"])
    criteria = ["Area registered in the Construction and Turnover Register",
                "Self-inspection against GEN + all applicable checklists, current revision, signed",
                "Zero failed checks and zero open hold points",
                "Concealed works inspected; ceilings released",
                "Wet-area flood tests and pressure tests passed",
                "Life-safety devices installed and tested; escape routes clear; emergency lighting tested",
                "Permanent power on; individual system tests completed",
                "Builder's clean done; temporary works removed; safe to enter",
                "Internal snag list closed or remaining items listed",
                "Document Submission Checklist complete"]
    for i, c in enumerate(criteria, 1):
        rf.append([f"E{i}", c, "", ""])
    dropdown(rf, "C4:C13", "yes_no")
    rf.append([])
    rf.append(["Submitted by (Contractor PM):", "", "Date:", ""])
    rf.append(["Entry check by (Project Management / Construction):", "", "Decision:", "Accepted for Inspection / Returned"])
    rf.append(["Engineering review (MEPF/FLS/plant):", "", "Return reason:", ""])
    for col, wdt in zip("ABCD", (8, 80, 14, 40)):
        rf.column_dimensions[col].width = wdt
    landscape(rf)

    doc = wb.create_sheet("Documents")
    header_row(doc, 1, ["#", "Document", "Applies to", "Attached / ref", "N/A reason"])
    md = pkg / "03_Construction-and-Turnover/Pre-Punchlist/Document_Submission_Checklist.md"
    if md.exists():
        for line in md.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and re.match(r"^D\d+$", cells[0]):
                doc.append(cells[:3] + ["", ""])
    for col, wdt in zip("ABCDE", (6, 70, 34, 24, 24)):
        doc.column_dimensions[col].width = wdt
    landscape(doc, "1:1")

    for rel, lname_map in ((SIR, {"status": "sir_status"}),
                           (RFPI, {"status": "rfpi_status", "docs_complete": "yes_no", "access_confirmed": "yes_no"}),
                           (PUNCH, {"category": "pl_category", "status": "pl_status", "discipline": "discipline",
                                    "date_basis": "date_basis"})):
        ws = wb.create_sheet(Path(rel).stem)
        with (pkg / rel).open(newline="", encoding="utf-8") as f:
            hdr = next(csv.reader(f))
        header_row(ws, 1, hdr)
        for r in data.get(rel, []):
            ws.append([r.get(h, "") for h in hdr])
        for ci, h in enumerate(hdr, 1):
            L = get_column_letter(ci)
            ws.column_dimensions[L].width = min(max(12, len(h) + 2), 40)
            if h in lname_map:
                dropdown(ws, f"{L}2:{L}1000", lname_map[h])
        ws.freeze_panes = "B2"
        landscape(ws, "1:1")

    lists.sheet_state = "hidden"
    wb.move_sheet("Lists", offset=len(wb.sheetnames))
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


# ----------------------------------------------------------------- offline single-file app
APP_TEMPLATE = Path(__file__).with_name("pre_punchlist_app.html")
SAMPLE_PUNCH = "03_Construction-and-Turnover/Pre-Punchlist/Samples/Sample_Punchlist_Heat_Pump_Room.csv"


PROG_BANDS = [("Accepted", {"Accepted"}),
              ("Under way", {"For Acceptance", "Reported Complete – Evidence Pending", "For Inspection", "Pending Verification", "In Progress"}),
              ("Blocked", {"Pending Dependency", "Rejected / Rework", "On Hold"}),
              ("Not started", {"Not Started"}),
              ("Unknown", {"Not Provided", "To Be Confirmed"})]


def programme(pkg: Path, today: dt.date | None = None) -> dict:
    """Everything the pre-opening dashboard shows, read from the CSV registers. Blank stays blank; nothing is estimated."""
    m = metrics(pkg, today)
    data = load(pkg)
    g = lambda rel: data.get(rel, [])
    mrr = [r for r in g(MRR) if r["status"] not in EXCLUDED]
    band = lambda st: next((n for n, ss in PROG_BANDS if st in ss), "Unknown")
    areas = [{"name": name, "ws": ws, "n": [sum(r["workstream"] in ws and band(r["status"]) == b for r in mrr) for b, _ in PROG_BANDS]}
             for name, ws in GROUPS.items()]
    tl = g("08_Schedule-and-Reporting/Integrated_Master_Timeline.csv")
    phases = [{"id": t["activity_id"], "d": t["activity_description"], "s": t["planned_start"], "f": t["planned_finish"], "basis": t["date_basis"],
               "n": sum(x.get("phase_window") == t["activity_id"] and x is not t for x in tl),
               "done": sum(x.get("phase_window") == t["activity_id"] and x is not t and x["status"] == "Complete" for x in tl)}
              for t in tl if t["activity_id"] == t.get("phase_window")]
    miles = [{"id": t["activity_id"], "d": t["activity_description"].replace("MILESTONE: ", ""), "s": t["planned_start"], "f": t["planned_finish"], "st": t["status"]}
             for t in tl if t["milestone"] == "Yes" and t["activity_id"] != t.get("phase_window")]
    rel = g("09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv")
    pk = {}
    for r in rel:
        pk.setdefault(r["package"], {"scope": r["proposed_scope"], "c": {}})["c"][r["condition"]] = [r["condition_description"], r["status"]]
    cnt = lambda rows, col: dict(Counter((r.get(col) or "No status recorded") for r in rows))
    mepf = g("04_Engineering-and-Commissioning/MEPF_System_Register.csv")
    depts = {}
    for r in g("06_Hotel-Operations/Departmental_Readiness_Register.csv"):
        d = depts.setdefault(r["department"], {"n": 0, "done": 0})
        d["n"] += 1; d["done"] += r["status"] in ("Complete", "Accepted", "Verified")
    return {
        "asOf": m["as_of"], "total": m["total"], "applicable": m["applicable"], "accepted": m["accepted"],
        "blockers": m["blockers_open"], "undated": m["undated"], "bands": [b for b, _ in PROG_BANDS], "areas": areas,
        "items": [{"id": r["item_id"], "ws": r["workstream"], "t": r["requirement"], "st": r["status"], "b": r["blocker_candidate"] == "Yes",
                   "who": r["responsible_party"], "next": r.get("outstanding_action", ""), "gaps": r.get("gap_refs", ""), "pkg": r.get("opening_package", "")} for r in mrr],
        "gaps": [{"id": x["gap_id"], "p": x["priority"], "cat": x["category"], "t": x["missing_or_conflicting_information"], "why": x["why_required"],
                  "who": x["request_owner"], "st": x["status"]} for x in g(GAPS)],
        "reqs": [{"id": x["request_id"], "p": x["priority"], "t": x["document_requested"], "from": x["requested_from"], "st": x["status"],
                  "gaps": x["linked_gap_ids"], "rcv": bool(x.get("date_received"))} for x in g("01_Source-Documents/Information_Request_List.csv")],
        "decisions": [{"id": x["decision_id"], "t": x["decision_required"], "auth": x["required_authority"], "st": x["status"],
                       "made": decision_made(data, x["decision_id"])} for x in g(DECISIONS)],
        "phases": phases, "miles": miles, "packages": pk,
        "risks": [{"id": x["risk_id"], "t": x["description"], "p": x["candidate_priority"], "st": x["status"], "who": x["owner"]} for x in g("07_Compliance-and-Risk/Master_Risk_and_Issue_Register.csv")],
        "util": [{"id": x["utility_id"], "t": x["service"], "st": x["status"]} for x in g("04_Engineering-and-Commissioning/Utility_Readiness_Register.csv")],
        "reg": [{"id": x["requirement_id"], "t": x["description"], "st": x["approval_status"]} for x in g("07_Compliance-and-Risk/Regulatory_Compliance_Register.csv")],
        "depts": depts,
        "counts": {"mepf": len(mepf), "mepfComm": cnt(mepf, "commissioning_status"),
                   "tests": len(g("04_Engineering-and-Commissioning/MEPF_Commissioning_Register.csv")),
                   "testsRun": sum(x.get("result", "") not in ("", "Not Tested") for x in g("04_Engineering-and-Commissioning/MEPF_Commissioning_Register.csv")),
                   "manpower": len(g("06_Hotel-Operations/Manpower_and_Training_Matrix.csv")),
                   "turnover": len(g(TURNOVER)), "rooms": len(g("05_Guestrooms-and-Facilities/Guestroom_Acceptance_Register.csv")),
                   "ppc": len(g(PPC)), "sir": len(g(SIR)), "rfpi": len(g(RFPI)), "punch": len(g(PUNCH)),
                   "handover": len(g("09_Phased-Opening-and-Handover/Operational_Handover_Register.csv")),
                   "deficiency": len(g("09_Phased-Opening-and-Handover/Post_Opening_Deficiency_Register.csv")),
                   "sources": len(g(SOURCES))},
    }


def _demo_guestrooms(checks):
    """Illustrative guestroom floors so the dashboard opens with something to read. Not the hotel's room inventory (IG-002)."""
    rtypes = {"K": {"name": "Typical King", "na": {"PPC-GRM-003": "No connecting door in this room type",
                                                   "PPC-GRB-017": "No pull cord specified for this room type"}},
              "T": {"name": "Typical Twin", "na": {"PPC-GRM-003": "No connecting door in this room type",
                                                   "PPC-GRB-017": "No pull cord specified for this room type"}},
              "S": {"name": "Corner Suite", "na": {"PPC-GRB-017": "No pull cord specified for this room type"}},
              "A": {"name": "Accessible King", "na": {}}}
    room = [c["id"] for c in checks if c["a"] in ("GEN", "GRM", "GRB")]
    fails = {"PPC-GRB-009": "Silicone gap at shower tray, bathroom wall side",
             "PPC-GRM-017": "Condensate tray overflows on pour test",
             "PPC-GEN-007": "Paint spots on carpet near wardrobe"}
    out = []
    for fl, done in (("L05", True), ("L06", False)):
        for n in range(1, 13):
            rt = "S" if n in (1, 12) else "A" if n == 6 else "T" if n % 2 == 0 else "K"
            num = f"{fl[1:]}{n:02d}"
            res = {k: {"v": "N/A", "note": v} for k, v in rtypes[rt]["na"].items()}
            if done and n <= 9:
                res.update({c: {"v": "Pass"} for c in room if c not in res})
                hit = [c for c, rng in (("PPC-GRB-009", range(5, 10)), ("PPC-GRM-017", range(7, 10)), ("PPC-GEN-007", (9,))) if n in rng]
                res.update({c: {"v": "Fail", "note": fails[c]} for c in hit})
            elif done or n <= 3:
                upto = 40 if done else 18
                res.update({c: {"v": "Pass"} for c in room[:upto] if c not in res})
            out.append({"id": f"{PROJECT['code']}-AREA-SAMPLE-{num}", "type": "GR", "rt": rt, "floor": fl, "inspector": "Sample inspector",
                        "res": res, "remarks": []})
    return out, rtypes


# ----------------------------------------------------------------- room inventory (IG-002)
ROOM_COLS = ["room_no", "floor", "room_type_code", "room_type_name", "opening_package", "accessible", "connecting_to", "notes"]
ROOM_REQUIRED = ["room_no", "floor", "room_type_code"]
# the real list goes here only once MD-012 allows project detail in this (public) repository; until then keep it
# outside and pass it with --rooms
ROOM_INVENTORY = "05_Guestrooms-and-Facilities/Room_Inventory.csv"
ROOM_PACKAGES = ["", "A", "B", "C", "F"]


class RoomListError(ValueError):
    """The room inventory file cannot be read; the message says why in plain words."""


def _xlsx_cell(c) -> tuple[str, bool, bool]:
    """(text, held a number, number lost possible leading zeros). Whole numbers lose '.0'; a zero-padded number
    format such as '0000' is applied, so 501 shown as 0501 in Excel reads as '0501'."""
    v = getattr(c, "value", None)
    if v is None:
        return "", False, False
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if not float(v).is_integer():
            return str(v), True, False
        s, fmt = str(int(v)), getattr(c, "number_format", "") or ""
        if re.fullmatch(r"0+", fmt):
            return s.zfill(len(fmt)), True, False
        return s, True, True
    return str(v).strip(), False, False


def read_rooms(path: Path) -> list[dict]:
    """Room inventory rows from .csv or .xlsx (first sheet, headers in row 1). Headers and values are trimmed;
    room numbers, floors, codes and packages are upper-cased. Empty rows are skipped. Each row keeps `_row`, its
    line in the file, and `_num_room`, True when room_no came from a number cell that may have lost leading zeros.
    Raises RoomListError when the file cannot be read."""
    suffix = path.suffix.lower()
    if suffix == ".xls":
        raise RoomListError(f"{path.name}: old Excel format (.xls); save it as .xlsx or .csv")
    raw = []
    if suffix in (".xlsx", ".xlsm"):
        from zipfile import BadZipFile
        from openpyxl import load_workbook
        try:
            ws = load_workbook(path, read_only=True, data_only=True).worksheets[0]
            grid = [(n, [_xlsx_cell(c) for c in r]) for n, r in enumerate(ws.iter_rows(), start=1)]
        except (BadZipFile, KeyError, OSError, ValueError) as e:  # a renamed CSV, a damaged or locked file
            raise RoomListError(f"{path.name}: not a readable .xlsx workbook ({type(e).__name__})") from e
        grid = [(n, cells) for n, cells in grid if any(t for t, _, _ in cells)]
        if grid:
            head = [t for t, _, _ in grid[0][1]]
            for n, cells in grid[1:]:
                d = {h: t for h, (t, _, _) in zip(head, cells)}
                d["_row"], d["_lossy"] = n, [h for h, (_, _, lossy) in zip(head, cells) if lossy]
                raw.append(d)
    else:
        for enc in ("utf-8-sig", "cp1252"):  # Excel's "CSV (Comma delimited)" on Windows writes cp1252
            try:
                text = path.read_text(encoding=enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            raise RoomListError(f"{path.name}: text encoding not recognised; save it as CSV UTF-8 or .xlsx")
        reader = csv.DictReader(io.StringIO(text, newline=""))
        for d in reader:
            d = dict(d)
            d["_row"], d["_lossy"] = reader.line_num, []
            raw.append(d)
    rows = []
    for r in raw:
        line, lossy = r.pop("_row"), {(h or "").strip().lower().replace(" ", "_") for h in r.pop("_lossy")}
        row = {(k or "").strip().lower().replace(" ", "_"): (v.strip() if isinstance(v, str) else "") for k, v in r.items() if k}
        if not any(row.values()):
            continue
        for c in ("room_no", "floor", "room_type_code", "opening_package", "connecting_to"):
            if c in row:  # absent columns stay absent so validate_rooms can name them
                row[c] = row[c].upper()
        if "accessible" in row:
            acc = row["accessible"].capitalize()
            row["accessible"] = {"Y": "Yes", "N": "No"}.get(acc, acc)
        row["_row"], row["_num_room"] = line, "room_no" in lossy
        rows.append(row)
    return rows


def room_type_names(rows: list[dict]) -> dict[str, str]:
    """One name per room type code: the name given on any row of that code, else the code itself."""
    out: dict[str, str] = {}
    for r in rows:
        if r.get("room_type_name") and r["room_type_code"] not in out:
            out[r["room_type_code"]] = r["room_type_name"]
    return {r["room_type_code"]: out.get(r["room_type_code"], r["room_type_code"]) for r in rows}


def validate_rooms(rows: list[dict]) -> Result:
    """Checks a room inventory before it is used. Errors block the app build and register rows."""
    res = Result()
    if not rows:
        res.err("room inventory has no rows")
        return res
    missing = [c for c in ROOM_REQUIRED if c not in rows[0]]
    if missing:
        res.err(f"room inventory is missing column(s): {', '.join(missing)} (expected {', '.join(ROOM_COLS)})")
        return res
    seen = Counter(r["room_no"] for r in rows)
    for n, k in seen.items():
        if k > 1:
            res.err(f"room {n!r} listed {k} times (if towers repeat numbers, prefix them, e.g. T1-0501)")
    by_id: dict[str, list] = {}
    for r in rows:
        by_id.setdefault(room_area_id(r), []).append(r)
    for aid, rs in by_id.items():
        if len({(r["floor"], r["room_no"]) for r in rs}) > 1:  # different rows, same id once '-' joins them
            res.err(f"{aid} would be the id of " + " and of ".join(f"floor {r['floor']} room {r['room_no']}" for r in rs)
                    + "; change a floor or room code so each room gets its own id")
    lossy = [r for r in rows if r.get("_num_room")]
    if lossy:
        res.warn(f"room_no was a number cell in {len(lossy)} row(s) (e.g. {lossy[0]['room_no']}): Excel drops leading zeros "
                 "there. If door signs read 0501, format the column as Text and send the list again")
    names: dict[str, set] = {}
    for i, r in enumerate(rows, start=2):
        where = f"row {r.get('_row', i)} (room {r['room_no'] or '?'})"
        if not re.match(r"^[A-Z0-9][A-Z0-9-]{0,11}$", r["room_no"]):
            res.err(f"{where}: room_no {r['room_no']!r} must be 1-12 letters, digits or '-'")
        if not re.match(r"^[A-Z0-9][A-Z0-9-]{0,5}$", r["floor"]):
            res.err(f"{where}: floor {r['floor']!r} must be 1-6 letters, digits or '-' (e.g. L05)")
        if not re.match(r"^[A-Z0-9]{1,6}$", r["room_type_code"]):
            res.err(f"{where}: room_type_code {r['room_type_code']!r} must be 1-6 letters or digits")
        if r.get("opening_package", "") not in ROOM_PACKAGES:
            res.err(f"{where}: opening_package {r['opening_package']!r} must be A, B, C, F or blank (not yet decided)")
        if r.get("accessible", "") not in ("", "Yes", "No"):
            res.err(f"{where}: accessible {r['accessible']!r} must be Yes, No or blank")
        con = r.get("connecting_to", "")
        if con and con == r["room_no"]:
            res.err(f"{where}: connecting_to names the room itself")
        elif con and con not in seen:
            res.err(f"{where}: connecting_to {con!r} is not a room in the list")
        elif con and next((x.get("connecting_to") for x in rows if x["room_no"] == con), "") != r["room_no"]:
            res.warn(f"{where}: connects to {con} but {con} does not list {r['room_no']} back")
        names.setdefault(r["room_type_code"], set()).add(r.get("room_type_name", ""))
    for code, ns in names.items():
        named = {n for n in ns if n}
        if len(named) > 1:
            res.err(f"room type {code!r} has different names: {sorted(named)}")
        elif not named:
            res.warn(f"room type {code!r} has no room_type_name; the code is shown instead")
        elif "" in ns:
            blank = sum(1 for r in rows if r["room_type_code"] == code and not r.get("room_type_name"))
            res.warn(f"room type {code!r}: {blank} row(s) have no room_type_name; {next(iter(named))!r} from the other rows is used")
    return res


def rooms_summary(rows: list[dict]) -> dict:
    """The facts IG-002 asks for, counted from the list (nothing estimated)."""
    floors = Counter(r["floor"] for r in rows)
    types = Counter(r["room_type_code"] for r in rows)
    tname = room_type_names(rows)
    return {"rooms": len(rows), "floors": dict(sorted(floors.items())),
            "types": {f"{c} {tname[c]}": n for c, n in sorted(types.items())},
            "accessible": sum(r.get("accessible") == "Yes" for r in rows),
            "accessible_unknown": sum(not r.get("accessible") for r in rows),
            "connecting_rooms": sum(bool(r.get("connecting_to")) for r in rows),
            "package": {(f"Package {p}" if p else "not decided (MD-002)"): n
                        for p, n in sorted(Counter(r.get("opening_package", "") for r in rows).items())}}


def room_area_id(r: dict) -> str:
    return f"{PROJECT['code']}-AREA-{r['floor']}-{r['room_no']}"


def room_register_rows(rows: list[dict]) -> dict[str, list[dict]]:
    """Draft rows for the turnover and guestroom acceptance registers, statuses honest (nothing reported yet)."""
    names = room_type_names(rows)
    tname = lambda r: names[r["room_type_code"]]
    pkg_ = lambda r: f"Package {r['opening_package']}" if r.get("opening_package") else "To Be Confirmed"
    turnover = [{"area_id": room_area_id(r), "building": PROJECT["name"], "floor_zone": r["floor"],
                 "area_description": f"Guestroom {r['room_no']} ({tname(r)})", "completion_status": "Not Provided",
                 "concealed_works_inspected": "", "ceiling_closure_released": "", "leak_test_reference": "",
                 "defects_open": "", "turnover_certificate_reference": "", "turnover_date": "", "accepted_by": "",
                 "status": "Not Started", "evidence_reference": "", "mrr_item_id": PROJECT["room_turnover_mrr_item"]} for r in rows]
    acceptance = [{"room_area_id": f"{PROJECT['code']}-RM-{r['floor']}-{r['room_no']}", "floor": r["floor"], "zone": "",
                   "opening_package": pkg_(r), "construction_completion_status": "Not Provided", "mepf_test_status": "Not Provided",
                   "fire_life_safety_status": "Not Provided", "it_status": "Not Provided", "housekeeping_status": "Not Started",
                   "defect_list": "", "evidence_reference": "", "acceptance_owner": "", "release_decision": "",
                   "status": "Not Started", "mrr_item_id": PROJECT["room_acceptance_mrr_item"]} for r in rows]
    return {TURNOVER: turnover, "05_Guestrooms-and-Facilities/Guestroom_Acceptance_Register.csv": acceptance}


def _inventory_guestrooms(rows: list[dict]):
    rtypes = {code: {"name": name, "na": {}} for code, name in room_type_names(rows).items()}
    rooms = [{"id": room_area_id(r), "type": "GR", "rt": r["room_type_code"], "floor": r["floor"], "inspector": "",
              "res": {}, "remarks": []} for r in sorted(rows, key=lambda x: (x["floor"], x["room_no"]))]
    return rooms, rtypes


def app_html(pkg: Path, standalone: bool = True, default_area: str = "HPR", rooms: Path | None = None) -> str:
    """Self-contained HTML checklist/punchlist app built from the checklist library (data embedded, works offline).
    With a room inventory (``rooms``, or ROOM_INVENTORY in the package) the app holds those rooms and no sample data."""
    import json
    configure(pkg)  # project code and name before anything builds an ID
    rooms = rooms or (pkg / ROOM_INVENTORY if (pkg / ROOM_INVENTORY).exists() else None)
    inv_rows = None
    if rooms:
        inv_rows = read_rooms(rooms)
        chk = validate_rooms(inv_rows)
        if chk.errors:
            raise ValueError("room inventory fails its checks: " + "; ".join(chk.errors[:5]))
    data = load(pkg)
    checks = [{"id": r["check_id"], "a": r["area_type"], "ad": r["area_type_description"], "d": r["discipline"],
               "c": r["check_item"], "m": r["method"], "e": r["evidence_required"], "r": r["acceptance_reference"],
               "h": r["hold_point"] == "Yes"} for r in data.get(PPC, [])]
    if not checks:
        raise ValueError(f"checklist library missing or empty: {PPC}")
    sample = []
    sp = pkg / SAMPLE_PUNCH
    if sp.exists():
        with sp.open(newline="", encoding="utf-8") as f:
            sample = [{"id": r["sample_id"], "loc": r["location_detail"], "d": r["discipline"], "ref": r["check_ref"],
                       "desc": r["description"], "cat": r["category"], "trade": r["responsible_trade"], "sample": True}
                      for r in csv.DictReader(f)]
    # demo state so the preview opens mid-use; cleared by "New inspection"
    res = {}
    for c in checks:
        if c["a"] == "GEN" or (c["a"] == default_area and len([x for x in res if x.startswith(f"PPC-{default_area}")]) < 20):
            res[c["id"]] = {"v": "Pass"}
    res.update({f"PPC-GEN-006": {"v": "Fail", "note": "Packaging left behind tank (sample)"},
                f"PPC-{default_area}-014": {"v": "Fail", "note": "T&P relief discharge not piped to drain (sample)"}})
    res2 = {k: v for k, v in res.items() if k.startswith("PPC-GEN")}
    res2[f"PPC-{default_area}-014"] = {"v": "Fail", "note": "T&P relief discharge not piped to drain (sample)"}
    if inv_rows:
        groom, rtypes = _inventory_guestrooms(inv_rows)
        # the preview's invented room types, so a phone that used the preview drops their typical-N/A lines
        payload = {"prog": programme(pkg), "checks": checks, "sample": [], "defaultArea": default_area,
                   "inventory": {"name": rooms.name, "rooms": len(inv_rows), "floors": len({r["floor"] for r in inv_rows})},
                   "sampleRtypes": _demo_guestrooms(checks)[1],
                   "demo": {"rtypes": rtypes, "rooms": groom, "areas": []}}
    else:
        groom, rtypes = _demo_guestrooms(checks)
        payload = {"prog": programme(pkg), "checks": checks, "sample": sample, "defaultArea": default_area, "demo": {"rtypes": rtypes, "rooms": groom, "areas": [
            {"id": f"{PROJECT['code']}-AREA-SAMPLE-{default_area}1", "type": default_area, "inspector": "Sample inspector", "res": res,
             "remarks": [{"t": "sample", "text": "Room locked; key from Engineering store. Heat pump HP-03 isolated during inspection (sample remark).", "photos": []}]},
            {"id": f"{PROJECT['code']}-AREA-SAMPLE-{default_area}2", "type": default_area, "inspector": "Sample inspector", "res": res2, "remarks": []}]}}
    # every '<' inside the embedded JSON becomes < (it only occurs inside strings), so no text from a register or
    # room list ('</script>', '<!--') can end or alter the script block
    template = APP_TEMPLATE.read_text(encoding="utf-8")
    if PROJECT["code"] != "GS" or PROJECT["name"] != "Grand Summit":
        # the template is written for the first instance; another package gets its own code and name
        # (project_settings keeps name to label-safe characters; html-escape as a second lock before substitution)
        import html as _html
        template = (template.replace("GS-AREA-", f"{PROJECT['code']}-AREA-").replace("GS-POM-", f"{PROJECT['code']}-POM-")
                    .replace("Grand Summit", _html.escape(PROJECT["name"], quote=True)))
    body = template.replace("__DATA__", json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c"))
    if not standalone:
        return body
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            + body.replace("</style>", "</style>\n</head><body>", 1) + "\n</body></html>\n")


# ----------------------------------------------------------------- field data import (app backup -> draft log rows)
APP_ID = "gs-prepunch"
_PHOTO_ID = re.compile(r"^IMG-[a-z0-9]{1,40}$")
_PHOTO_URL = re.compile(r"^data:image/(jpeg|png|webp);base64,([A-Za-z0-9+/]+={0,2})$")
_PHOTO_EXT = {"jpeg": "jpg", "png": "png", "webp": "webp"}


class BackupError(ValueError):
    pass


def read_backup(path: Path) -> dict:
    """The app's backup file ("Save backup file", or a Drive backup from the Google sync): {app, v, saved, state[, photos]}.
    The file comes from a phone, so nothing in it is trusted: shapes are checked here and every value again on use."""
    import json
    if path.suffix.lower() != ".json":
        raise BackupError(f"{path.name}: give the app's backup file (.json); the spreadsheet export has no area types "
                          "or photos, so it cannot be imported")
    try:
        j = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        raise BackupError(f"{path.name}: not a JSON backup ({e})") from None
    st = j.get("state") if isinstance(j, dict) else None
    if (not isinstance(j, dict) or j.get("app") != APP_ID or not isinstance(st, dict) or not isinstance(st.get("areas"), dict)
            or not isinstance(st.get("punch", []), list) or not isinstance(j.get("photos", {}), dict)):
        raise BackupError(f"{path.name}: not a backup from the pre-punchlist app")
    return j


def _area_tally(area: dict, checks: list[dict]) -> dict:
    """Python twin of the app's tally(): the checks that apply to the area and how they were answered."""
    kinds = ["GRM", "GRB"] if area.get("type") == "GR" else [str(area.get("type", ""))]
    app = [c for c in checks if c["area_type"] == "GEN" or c["area_type"] in kinds]
    res = area.get("res") if isinstance(area.get("res"), dict) else {}
    t = {"kinds": kinds, "total": len(app), "pass": 0, "fail": 0, "na": 0, "blank": 0, "holds": 0, "na_no_reason": 0,
         "revs": sorted({c.get("checklist_rev", "") for c in app} - {""})}
    for c in app:
        r = res.get(c["check_id"])
        r = r if isinstance(r, dict) else {}
        v = r.get("v")
        if v == "Pass":
            t["pass"] += 1
        elif v == "Fail":
            t["fail"] += 1
        elif v == "N/A":
            t["na"] += 1
            t["na_no_reason"] += not r.get("note")
        else:
            t["blank"] += 1
        if c.get("hold_point") == "Yes" and v not in ("Pass", "N/A"):
            t["holds"] += 1
    return t


def _next_ids(rows: list[dict], idc: str, prefix: str, width: int):
    used = [int(m.group(1)) for r in rows if (m := re.fullmatch(rf"{prefix}-(\d+)", r.get(idc, "")))]
    n = max(used, default=0)
    while True:
        n += 1
        yield f"{prefix}-{n:0{width}d}"


def _header(pkg: Path, rel: str) -> list[str]:
    with (pkg / rel).open(newline="", encoding="utf-8-sig") as f:
        return next(csv.reader(f))


def _text(v) -> str:
    return " ".join(str(v).split()) if isinstance(v, (str, int, float)) else ""


def _csv_safe(v):
    """Neutralise CSV formula injection in untrusted field data. Excel/Sheets evaluate a cell that begins with
    ``=`` ``+`` ``-`` ``@`` ``\\t`` or ``\\r`` as a formula on open, so IMPORTXML/HYPERLINK/DDE in a draft row
    can exfiltrate neighbouring cells. Prefix with a single quote so the cell renders as literal text instead."""
    if isinstance(v, str) and v and v[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + v
    return v


def import_rows(pkg: Path, backup: dict, label: str):
    """Map one app backup to draft rows for the Self-Inspection Log and the Punchlist Log.

    Returns (rows per register, notes, photo files {relative path: bytes}). Nothing is invented: a value the phone
    does not hold stays blank and the notes say so. Self-inspections are Draft (signing is the contractor QA/QC's act,
    with evidence). No RFPI rows: the app shows whether the entry criteria are met but does not record a submission."""
    import base64
    data = load(pkg)
    checks, st = data.get(PPC, []), backup["state"]
    area_ok = re.compile(REGISTERS[TURNOVER][1])
    registered = {r["area_id"] for r in data.get(TURNOVER, [])}
    photos_in = backup.get("photos") or {}
    notes: list[str] = []
    files: dict[str, bytes] = {}

    def photo_refs(ids, what: str) -> str:
        out = []
        for pid in ids if isinstance(ids, list) else []:
            if not isinstance(pid, str) or not _PHOTO_ID.match(pid):
                notes.append(f"{what}: photo id {str(pid)[:40]!r} is not one the app makes; left out")
                continue
            m = _PHOTO_URL.match(photos_in.get(pid, "") if isinstance(photos_in.get(pid), str) else "")
            if not m:
                notes.append(f"{what}: photo {pid} is not in this backup (a Drive backup keeps photos as separate files "
                              "in its folder); the reference is kept")
                out.append(f"photos/{pid}")
                continue
            try:
                blob = base64.b64decode(m.group(2), validate=True)
            except ValueError:
                notes.append(f"{what}: photo {pid} is damaged; left out")
                continue
            name = f"photos/{pid}.{_PHOTO_EXT[m.group(1)]}"
            files[name] = blob
            out.append(name)
        return ";".join(out)

    sir_rows, sir_ids = [], _next_ids(data.get(SIR, []), "sir_id", "SIR", 3)
    skipped = Counter()
    for aid in sorted(st["areas"]):
        area = st["areas"][aid]
        if "-AREA-SAMPLE-" in aid:
            skipped["sample areas"] += 1
            continue
        if not isinstance(area, dict) or not area_ok.match(aid):
            notes.append(f"area {aid[:60]!r}: not a {PROJECT['code']}-AREA- id; left out")
            continue
        t = _area_tally(area, checks)
        if t["pass"] + t["fail"] + t["na"] == 0:
            skipped["areas not started"] += 1
            continue
        if t["blank"]:
            notes.append(f"area {aid}: {t['blank']} of {t['total']} checks not done; a self-inspection record needs every check answered")
            continue
        if aid not in registered:
            notes.append(f"area {aid}: not in the Construction Turnover Register (entry criterion E1); register it before adding its rows")
        if t["na_no_reason"]:
            notes.append(f"area {aid}: {t['na_no_reason']} N/A answers have no reason (entry criterion E2)")
        inspector = _text(area.get("inspector"))
        if not inspector:
            notes.append(f"area {aid}: the app names no inspector")
        sir_rows.append({"sir_id": next(sir_ids), "area_id": aid, "area_types": ";".join(["GEN"] + t["kinds"]),
                         "checklist_rev": ";".join(t["revs"]), "items_total": t["total"], "items_pass": t["pass"],
                         "items_fail": t["fail"], "items_na": t["na"], "open_hold_points": t["holds"],
                         "inspected_by_contractor": inspector, "status": "Draft", "evidence_reference": label,
                         "remarks": f"Imported from the pre-punchlist app ({label}); draft until the contractor's QA/QC signs it"})

    pl_rows, pl_ids = [], _next_ids(data.get(PUNCH, []), "punch_id", "PL", 4)
    for p in st.get("punch", []):
        if not isinstance(p, dict):
            continue
        if p.get("sample"):
            skipped["sample punch items"] += 1
            continue
        app_id, aid, status, cat = _text(p.get("id")), _text(p.get("area")), _text(p.get("status")), _text(p.get("cat"))
        what = f"app punch item {app_id or '(no id)'}"
        if not area_ok.match(aid) or "-AREA-SAMPLE-" in aid:
            notes.append(f"{what}: area {aid[:60]!r} is not a site area; left out")
            continue
        if status not in PL_STATUSES or cat not in PL_CATEGORIES:
            notes.append(f"{what}: status {status[:40]!r} or category {cat[:40]!r} is not on the controlled list; left out")
            continue
        closed = status == "Verified Closed"
        pl_rows.append({"punch_id": next(pl_ids), "area_id": aid, "location_detail": _text(p.get("loc")),
                        "discipline": _text(p.get("d")), "check_ref": _text(p.get("ref")), "description": _text(p.get("desc")),
                        "category": cat, "photo_before": photo_refs(p.get("photos"), what),
                        "responsible_trade": _text(p.get("trade")), "date_basis": "Not Set",
                        "rectified_by": _text(p.get("rb")), "verified_by": _text(p.get("vb")) if closed else "",
                        "photo_after": photo_refs(p.get("after"), what), "status": status,
                        "deferral_authority": _text(p.get("da")) if status == "Deferred – Approved" else "",
                        "remarks": f"Imported from the pre-punchlist app ({label}); app id {app_id}"
                                   + (f"; same issue as group {_text(p.get('group'))}" if p.get("group") else "")})
    if pl_rows:
        notes.append("punch items: fill rfpi_ref (the inspected request they were raised against), raised_by and raised_date; "
                     "rectified and verified items also need their dates. The app does not record these.")
    notes += [f"skipped {n} {k}" for k, n in skipped.items()]
    rows = {}
    for rel, new in ((SIR, sir_rows), (PUNCH, pl_rows)):
        cols = _header(pkg, rel)
        rows[rel] = [{c: r.get(c, "") for c in cols} for r in new]
    return rows, notes, files


def check_drafts(pkg: Path, rows: dict[str, list[dict]]) -> list[str]:
    """What the checker would say if the drafts were appended to the logs as they are (on a copy; the package is untouched)."""
    import shutil
    import tempfile
    ids = {str(r[REGISTERS[rel][0]]) for rel, new in rows.items() for r in new}
    if not ids:
        return []
    with tempfile.TemporaryDirectory() as tmp:
        cp = Path(tmp) / "pkg"
        shutil.copytree(pkg, cp, ignore=shutil.ignore_patterns("*.md", "*.xlsx", "*.html", "*.pdf"))
        for rel, new in rows.items():
            if new:
                if not (cp / rel).read_bytes().endswith(b"\n"):
                    with (cp / rel).open("a", encoding="utf-8") as f:
                        f.write("\n")
                with (cp / rel).open("a", newline="", encoding="utf-8") as f:
                    csv.DictWriter(f, fieldnames=list(new[0])).writerows(new)
        res = validate(cp)
    configure(pkg)
    return [e for e in res.errors if re.search(r"\b(" + "|".join(map(re.escape, ids)) + r")\b", e)]


def _git_root(p: Path) -> Path | None:
    for d in (p, *p.parents):
        if (d / ".git").exists():
            return d
    return None


def import_backup(pkg: Path, backup_path: Path, out: Path, allow_repo: bool = False) -> tuple[dict, list[str], list[str]]:
    """Write the drafts, photo files and notes into ``out``. Field data names people and carries photos; the repository
    is public, so ``out`` may not be inside the package or the package's repository unless ``allow_repo``."""
    pkg_r, out_r = pkg.resolve(), out.resolve()
    if out_r == pkg_r or pkg_r in out_r.parents:
        raise BackupError("the drafts go in a folder of their own, not inside the package: review them, then append the rows")
    root = _git_root(pkg_r)
    if root and not allow_repo and (out_r == root or root in out_r.parents):
        raise BackupError(f"{out} is inside the repository ({root}); field data names people and carries photos, "
                          "so write it elsewhere (or pass --allow-repo for a private repository)")
    backup = read_backup(backup_path)
    label = f"{backup_path.name} saved {_text(backup.get('saved'))[:30] or 'unknown'}"
    rows, notes, files = import_rows(pkg, backup, label)
    findings = check_drafts(pkg, rows)
    out.mkdir(parents=True, exist_ok=True)
    for rel, new in rows.items():
        with (out / (Path(rel).stem + ".draft.csv")).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=_header(pkg, rel))
            w.writeheader()
            # draft rows come from an untrusted phone backup; neutralise formula-starting characters so
            # a reviewer who opens the .draft.csv in Excel/Sheets does not run a cell as a formula
            w.writerows([{k: _csv_safe(v) for k, v in r.items()} for r in new])
    for name, blob in files.items():
        dest = (out / name).resolve()
        if out_r not in dest.parents:  # ids are checked above; this is the second lock
            raise BackupError(f"refusing to write {name} outside {out}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(blob)
    lines = [f"# Import of {backup_path.name}", "", f"Package: {PROJECT['name']} ({PROJECT['code']}). Source: {label}.", "",
             "Drafts only. Review each row, complete the blanks, then append it to the log named in the file name.", "",
             f"- Self-inspection drafts: {len(rows[SIR])}", f"- Punch item drafts: {len(rows[PUNCH])}",
             f"- Photo files written: {len(files)}", "", "## Notes", ""] + [f"- {n}" for n in notes or ["none"]]
    lines += ["", "## What the checker reports if the drafts are appended as they are", ""] + [f"- {e}" for e in findings or ["nothing"]]
    (out / "import_notes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return rows, notes, findings


# ----------------------------------------------------------------- cli
def qa_report(pkg: Path, res: Result) -> str:
    data = load(pkg)
    lines = [f"# {PROJECT['name']} — Register QA Report", "",
             "> Generated by `tools/pre-opening-readiness/por_tool.py validate --report`. Re-run after every register change.", "",
             f"- Result: **{'PASS' if not res.errors else 'FAIL'}** — {len(res.errors)} error(s), {len(res.warnings)} warning(s)",
             "", "## Registers checked", "", "| Register | Rows |", "|---|---|"]
    lines += [f"| `{rel}` | {len(rows)} |" for rel, rows in data.items()]
    lines += ["", "## Rules enforced", "",
              "- Unique, stable IDs matching the FBPOIS-POR-0001 pattern per register.",
              "- Controlled values for status, evidence class, risk rating, priority, date basis, workstream.",
              "- Every cross-reference resolves (dependencies, gaps, sources, MRR links, tests, timeline links).",
              "- No dependency cycles; every one of WS-01..WS-14 has items.",
              "- Planned/target dates must carry a date basis; dates are ISO.",
              "- For Acceptance / Accepted / Not Applicable need evidence; Accepted also needs verifier, approver, date.",
              "- Verified/accepted evidence classes need an evidence reference; Resolved gaps need evidence + resolution.",
              "- No risk rating before the risk method is accepted; no critical path without duration + calendar.",
              "- Package conditions cannot be Satisfied/Authorized without evidence and authority.",
              "- Pre-punchlist (GS-POM-005-A): no inspection request accepted without a signed self-inspection with zero fails "
              "and zero open hold points, complete documents and a reviewer; punch items need an inspected request; "
              "Verified Closed needs an independent verifier, date and after photo; category A cannot be deferred, "
              "and nothing is deferred until the residual-defect process (MD-009) is decided.", ""]
    lines += ["## Errors", ""] + ([f"- {e}" for e in res.errors] or ["- none"])
    lines += ["", "## Warnings", ""] + ([f"- {w}" for w in res.warnings] or ["- none"])
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate"); v.add_argument("package"); v.add_argument("--report")
    d = sub.add_parser("dashboard"); d.add_argument("package"); d.add_argument("--out"); d.add_argument("--as-of")
    x = sub.add_parser("workbook"); x.add_argument("package"); x.add_argument("out")
    k = sub.add_parser("kit"); k.add_argument("package"); k.add_argument("out")
    h = sub.add_parser("app"); h.add_argument("package"); h.add_argument("out"); h.add_argument("--fragment", action="store_true")
    h.add_argument("--rooms", type=Path, help="room inventory .csv/.xlsx: build with these rooms instead of the sample floors")
    rm = sub.add_parser("rooms", help="check a room inventory, print the IG-002 facts, optionally write draft register rows")
    rm.add_argument("package"); rm.add_argument("inventory", type=Path)
    rm.add_argument("--rows", type=Path, help="folder for draft turnover and guestroom acceptance register rows")
    ini = sub.add_parser("init", help="scaffold a new POR instance (header-only registers + generic checklist library)")
    ini.add_argument("package", help="new, empty folder"); ini.add_argument("--from", dest="source", type=Path, required=True,
                                                                        help="an existing package to take register headers from")
    ini.add_argument("--code", required=True, help="2-4 capital letters, e.g. HX"); ini.add_argument("--name", required=True)
    im = sub.add_parser("import", help="turn a pre-punchlist app backup into draft self-inspection and punchlist log rows")
    im.add_argument("package"); im.add_argument("backup", type=Path, help="the app's backup file (.json)")
    im.add_argument("--out", type=Path, required=True, help="folder for the drafts, outside the repository")
    im.add_argument("--allow-repo", action="store_true", help="allow --out inside the repository (private repositories only)")
    a = ap.parse_args(argv)
    pkg = Path(a.package)
    if a.cmd == "init":
        try:
            written = init_package(pkg, a.source, a.code, a.name)
        except (ValueError, FileExistsError, FileNotFoundError) as e:
            print(f"refusing to scaffold: {e}", file=sys.stderr)
            return 2
        print(f"scaffolded {pkg} for {a.name} ({a.code}): {len(written)} registers, header only, plus {PROJECT_FILE}")
        print("validate will report the missing workstream items until the Master Readiness Register is filled")
        return 0
    if not pkg.is_dir():
        print(f"not a directory: {pkg}", file=sys.stderr)
        return 2
    configure(pkg)
    if a.cmd == "validate":
        res = validate(pkg)
        for e in res.errors:
            print("ERROR", e)
        for w_ in res.warnings:
            print("WARN ", w_)
        print(f"{'PASS' if not res.errors else 'FAIL'}: {len(res.errors)} errors, {len(res.warnings)} warnings")
        if a.report:
            Path(a.report).write_text(qa_report(pkg, res), encoding="utf-8")
        return 1 if res.errors else 0
    if a.cmd == "dashboard":
        md = dashboard_md(pkg, dt.date.fromisoformat(a.as_of) if a.as_of else None)
        if a.out:
            Path(a.out).write_text(md, encoding="utf-8")
        else:
            print(md)
        return 0
    if a.cmd == "app":
        if a.rooms and not a.rooms.is_file():
            print(f"no such file: {a.rooms}", file=sys.stderr)
            return 2
        res = validate(pkg)
        if res.errors:
            print("refusing to build app: registers fail validation", file=sys.stderr)
            return 1
        try:
            html = app_html(pkg, standalone=not a.fragment, rooms=a.rooms)
        except ValueError as e:
            print(f"refusing to build app: {e}", file=sys.stderr)
            return 1
        Path(a.out).write_text(html, encoding="utf-8")
        print(f"wrote {a.out}")
        return 0
    if a.cmd == "rooms":
        if not a.inventory.is_file():
            print(f"no such file: {a.inventory}", file=sys.stderr)
            return 2
        try:
            rows = read_rooms(a.inventory)
        except RoomListError as e:
            print(f"ERROR {e}")
            return 1
        res = validate_rooms(rows)
        for e in res.errors:
            print("ERROR", e)
        for w_ in res.warnings:
            print("WARN ", w_)
        if res.errors:
            print(f"FAIL: {len(res.errors)} errors, {len(res.warnings)} warnings")
            return 1
        s = rooms_summary(rows)
        print(f"PASS: {s['rooms']} rooms on {len(s['floors'])} floors ({len(res.warnings)} warnings)")
        print("  floors: " + ", ".join(f"{k} {v}" for k, v in s["floors"].items()))
        print("  room types: " + ", ".join(f"{k} {v}" for k, v in s["types"].items()))
        print(f"  accessible: {s['accessible']} (not stated: {s['accessible_unknown']})   connecting: {s['connecting_rooms']}")
        print("  opening package: " + ", ".join(f"{k} {v}" for k, v in s["package"].items()))
        if a.rows:
            a.rows.mkdir(parents=True, exist_ok=True)
            data = load(pkg)
            for rel, new in room_register_rows(rows).items():
                idc = REGISTERS[rel][0]
                have = {r[idc] for r in data.get(rel, [])}
                fresh = [r for r in new if r[idc] not in have]
                out = a.rows / (Path(rel).stem + ".rows.csv")
                with out.open("w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=list(new[0]))  # same column order as the register
                    w.writeheader()
                    # inventory values come from an untrusted .csv/.xlsx; neutralise formula-starting characters
                    w.writerows([{k: _csv_safe(v) for k, v in r.items()} for r in fresh])
                print(f"  wrote {out} ({len(fresh)} new rows, {len(new) - len(fresh)} already registered; append to {rel})")
        return 0
    if a.cmd == "import":
        if not a.backup.is_file():
            print(f"no such file: {a.backup}", file=sys.stderr)
            return 2
        try:
            rows, notes, findings = import_backup(pkg, a.backup, a.out, a.allow_repo)
        except BackupError as e:
            print(f"refusing to import: {e}", file=sys.stderr)
            return 1
        print(f"wrote {a.out}: {len(rows[SIR])} self-inspection drafts, {len(rows[PUNCH])} punch item drafts "
              f"({len(notes)} notes, {len(findings)} checker findings; see import_notes.md)")
        return 0
    if a.cmd in ("workbook", "kit"):
        res = validate(pkg)
        if res.errors:
            print(f"refusing to build {a.cmd}: registers fail validation", file=sys.stderr)
            return 1
        (workbook if a.cmd == "workbook" else kit)(pkg, Path(a.out))
        print(f"wrote {a.out}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
