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


def load(pkg: Path) -> dict[str, list[dict]]:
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
    method_ok = any(r["item_id"] == "GS-PGM-GOV-005" and r["status"] == "Accepted" for r in data.get(MRR, []))
    for k in data.get("07_Compliance-and-Risk/Master_Risk_and_Issue_Register.csv", []):
        if k.get("initial_rating") not in ("Unassessed", "") and not method_ok:
            res.err(f"risk:{k['risk_id']}: rated {k['initial_rating']!r} before the risk method (GS-PGM-GOV-005) is Accepted")
    # package release: authorized rows need evidence and authority
    for p in data.get("09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv", []):
        if p.get("status") in ("Satisfied", "Authorized") and not (p.get("evidence_reference") and p.get("assessed_by")):
            res.err(f"release:{p['release_row_id']}: {p['status']} requires evidence_reference and assessed_by")
        if p.get("status") == "Authorized" and not (p.get("authorized_by") and p.get("authorization_date")):
            res.err(f"release:{p['release_row_id']}: Authorized requires authorized_by and authorization_date")
    _validate_pre_punchlist(data, res)
    return res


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
            if not decision_made(data, "MD-009"):  # GS-POM-005-A s6: B/C deferral only under the residual-defect process
                res.err(f"punch:{pid}: no item can be deferred until management decides the residual-defect process (MD-009)")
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
    out = [f"# Grand Summit — Management Readiness Dashboard (computed {m['as_of']})", "",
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
    dash["A1"] = "Grand Summit — Management Readiness Dashboard (live formulas from Master_Readiness)"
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
        ("Grand Summit — Contractor Pre-Punchlist Kit (GS-POM-005-A Rev 0)", Font(bold=True, size=14)),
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
        ws["A2"] = "Area ID: GS-AREA-____________   Floor/zone: __________   Rooms: ______________________   SIR no.: SIR-____"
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
                 ["SIR number", "SIR-____"], ["Area ID", "GS-AREA-"], ["Building / floor / zone", ""], ["Rooms included", ""],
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
    rf.append(["Request for Initial Punchlist Inspection — RFPI-____   Area: GS-AREA-________   SIR: SIR-____"])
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
            out.append({"id": f"GS-AREA-SAMPLE-{num}", "type": "GR", "rt": rt, "floor": fl, "inspector": "Sample inspector",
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
    return f"GS-AREA-{r['floor']}-{r['room_no']}"


def room_register_rows(rows: list[dict]) -> dict[str, list[dict]]:
    """Draft rows for the turnover and guestroom acceptance registers, statuses honest (nothing reported yet)."""
    names = room_type_names(rows)
    tname = lambda r: names[r["room_type_code"]]
    pkg_ = lambda r: f"Package {r['opening_package']}" if r.get("opening_package") else "To Be Confirmed"
    turnover = [{"area_id": room_area_id(r), "building": "Grand Summit", "floor_zone": r["floor"],
                 "area_description": f"Guestroom {r['room_no']} ({tname(r)})", "completion_status": "Not Provided",
                 "concealed_works_inspected": "", "ceiling_closure_released": "", "leak_test_reference": "",
                 "defects_open": "", "turnover_certificate_reference": "", "turnover_date": "", "accepted_by": "",
                 "status": "Not Started", "evidence_reference": "", "mrr_item_id": "GS-WS01-CON-002"} for r in rows]
    acceptance = [{"room_area_id": f"GS-RM-{r['floor']}-{r['room_no']}", "floor": r["floor"], "zone": "",
                   "opening_package": pkg_(r), "construction_completion_status": "Not Provided", "mepf_test_status": "Not Provided",
                   "fire_life_safety_status": "Not Provided", "it_status": "Not Provided", "housekeeping_status": "Not Started",
                   "defect_list": "", "evidence_reference": "", "acceptance_owner": "", "release_decision": "",
                   "status": "Not Started", "mrr_item_id": "GS-WS06-RMS-002"} for r in rows]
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
            {"id": f"GS-AREA-SAMPLE-{default_area}1", "type": default_area, "inspector": "Sample inspector", "res": res,
             "remarks": [{"t": "sample", "text": "Room locked; key from Engineering store. Heat pump HP-03 isolated during inspection (sample remark).", "photos": []}]},
            {"id": f"GS-AREA-SAMPLE-{default_area}2", "type": default_area, "inspector": "Sample inspector", "res": res2, "remarks": []}]}}
    # every '<' inside the embedded JSON becomes < (it only occurs inside strings), so no text from a register or
    # room list ('</script>', '<!--') can end or alter the script block
    body = APP_TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c"))
    if not standalone:
        return body
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            + body.replace("</style>", "</style>\n</head><body>", 1) + "\n</body></html>\n")


# ----------------------------------------------------------------- cli
def qa_report(pkg: Path, res: Result) -> str:
    data = load(pkg)
    lines = ["# Grand Summit — Register QA Report", "",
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
    a = ap.parse_args(argv)
    pkg = Path(a.package)
    if not pkg.is_dir():
        print(f"not a directory: {pkg}", file=sys.stderr)
        return 2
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
                    w.writeheader(); w.writerows(fresh)
                print(f"  wrote {out} ({len(fresh)} new rows, {len(new) - len(fresh)} already registered; append to {rel})")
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
