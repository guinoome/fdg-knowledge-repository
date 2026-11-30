"""Tests for por_tool. Run: python -m pytest tools/pre-opening-readiness -q"""
import csv
import datetime as dt
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import por_tool as t  # noqa: E402

REPO = HERE.parent.parent
PKG = REPO / "16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)" / "07_Pre_Opening_Readiness" / "Grand_Summit"


@pytest.fixture
def pkg(tmp_path):
    dst = tmp_path / "pkg"
    shutil.copytree(PKG, dst, ignore=shutil.ignore_patterns("*.md", "*.xlsx"))
    return dst


def edit(pkg, rel, row_id, **changes):
    p = pkg / rel
    with p.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        header = list(rows[0].keys())
    col = t.REGISTERS[rel][0]
    hit = [r for r in rows if r[col] == row_id]
    assert hit, row_id
    hit[0].update(changes)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def append(pkg, rel, row):
    p = pkg / rel
    with p.open(newline="", encoding="utf-8") as f:
        header = next(csv.reader(f))
    with p.open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, header, lineterminator="\n").writerow(row)


def errors(pkg):
    return t.validate(pkg).errors


# ---------- the committed baseline itself
def test_committed_baseline_passes():
    res = t.validate(PKG)
    assert res.errors == []


def test_baseline_makes_no_completion_claims():
    rows = t.load(PKG)[t.MRR]
    assert all(r["status"] not in ("Accepted", "For Acceptance") for r in rows)
    assert all(r["evidence_class"] not in ("Verified fact", "Verified complete", "Accepted") for r in rows)
    assert all(r["risk_rating"] == "Unassessed" for r in rows)
    assert all(not r["target_date"] and not r["planned_start"] for r in rows)  # no invented dates


def test_brief_gap_ids_present():
    ids = {g["gap_id"] for g in t.load(PKG)[t.GAPS]}
    assert {f"IG-{i:03d}" for i in range(1, 25)} <= ids


# ---------- negative tests: the checker must catch each defect
def test_duplicate_id(pkg):
    append(pkg, t.MRR, {"item_id": "GS-WS01-CON-001", "workstream": "WS-01", "status": "Not Started", "evidence_class": "Proposal",
                        "risk_rating": "Unassessed", "blocker_candidate": "No", "date_basis": "Not Set"})
    assert any("duplicate id 'GS-WS01-CON-001'" in e for e in errors(pkg))


def test_bad_status(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-001", status="Done")
    assert any("status='Done'" in e for e in errors(pkg))


def test_dangling_dependency(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-002", dependency_ids="GS-WS01-CON-999")
    assert any("GS-WS01-CON-999" in e for e in errors(pkg))


def test_dangling_gap_link(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-002", gap_refs="IG-999")
    assert any("IG-999" in e for e in errors(pkg))


def test_accepted_without_evidence(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-005", status="Accepted")
    e = errors(pkg)
    assert any("requires evidence_reference" in x for x in e)
    assert any("Accepted requires approver" in x or "Accepted requires actual_completion_date" in x for x in e)


def test_accepted_with_full_record_passes(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-005", status="Accepted", evidence_class="Accepted", evidence_reference="INSP-001 rev A p.2",
         actual_completion_date="2026-12-10")
    assert errors(pkg) == []


def test_verified_fact_needs_evidence(pkg):
    edit(pkg, t.MRR, "GS-WS02-UTL-001", evidence_class="Verified fact")
    assert any("requires evidence_reference" in e for e in errors(pkg))


def test_unlabelled_date(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-001", target_date="2026-12-15")
    assert any("date_basis is 'Not Set'" in e for e in errors(pkg))


def test_labelled_provisional_date_ok(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-001", target_date="2026-12-15", date_basis="Provisional")
    assert errors(pkg) == []


def test_non_iso_date(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-001", target_date="15/12/2026", date_basis="Provisional")
    assert any("not an ISO date" in e for e in errors(pkg))


def test_cycle(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-001", dependency_ids="GS-WS01-CON-002")
    assert any("dependency cycle" in e for e in errors(pkg))


def test_workstream_coverage(pkg):
    p = pkg / t.MRR
    rows = [r for r in csv.DictReader(p.open(encoding="utf-8")) if r["workstream"] != "WS-12"]
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    assert any("WS-12 has no readiness items" in e for e in errors(pkg))


def test_resolved_gap_needs_evidence(pkg):
    edit(pkg, t.GAPS, "IG-001", status="Resolved")
    assert any("Resolved requires" in e for e in errors(pkg))


def test_risk_rated_before_method(pkg):
    edit(pkg, "07_Compliance-and-Risk/Master_Risk_and_Issue_Register.csv", "R-001", initial_rating="Critical")
    assert any("before the risk method" in e for e in errors(pkg))


def test_critical_path_without_logic(pkg):
    edit(pkg, "08_Schedule-and-Reporting/Integrated_Master_Timeline.csv", "TL-003", critical_path="Yes")
    assert any("critical_path=Yes" in e for e in errors(pkg))


TL = "08_Schedule-and-Reporting/Integrated_Master_Timeline.csv"


def test_timeline_asymmetric_link(pkg):
    edit(pkg, TL, "TL-120", predecessor_ids="TL-118;TL-101")
    assert any("does not list TL-120 as successor" in e for e in errors(pkg))


def test_timeline_successor_before_predecessor(pkg):
    edit(pkg, TL, "TL-160", planned_start="2026-12-01")
    assert any("before predecessor TL-157" in e for e in errors(pkg))


def test_timeline_cycle(pkg):
    edit(pkg, TL, "TL-101", predecessor_ids="TL-115", successor_ids="TL-103;TL-104;TL-115")
    edit(pkg, TL, "TL-115", successor_ids="TL-116;TL-151;TL-101")
    assert any("timeline: dependency cycle" in e for e in errors(pkg))


def test_timeline_activities_link_to_mrr():
    rows = t.load(PKG)[TL]
    acts = [r for r in rows if r["activity_id"] >= "TL-100"]
    assert len(acts) >= 40 and all(r["mrr_item_ids"] for r in acts)
    assert all(r["critical_path"] == "Not calculated" and not r["duration_days"] for r in rows)


def test_package_authorized_without_authority(pkg):
    edit(pkg, "09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv", "PKG-A-C5", status="Authorized")
    e = errors(pkg)
    assert any("requires evidence_reference and assessed_by" in x for x in e)
    assert any("Authorized requires authorized_by" in x for x in e)


def test_same_person_all_roles_warns(pkg):
    edit(pkg, t.MRR, "GS-WS01-CON-001", responsible_party="X", verifier="X", approver="X")
    assert any("responsible = verifier = approver" in w for w in t.validate(pkg).warnings)


# ---------- dashboard
def test_dashboard_counts_unknown_separately(pkg):
    m = t.metrics(pkg, dt.date(2026, 11, 30))
    assert m["accepted"] == 0
    assert m["applicable"] == m["total"]
    assert sum(m["bands"].values()) == m["applicable"]
    assert m["bands"]["Unknown (Not Provided / TBC)"] > 0


def test_dashboard_excludes_not_applicable_and_counts_overdue(pkg):
    edit(pkg, t.MRR, "GS-WS12-PRC-003", status="Not Applicable", evidence_reference="MD-0xx rationale")
    edit(pkg, t.MRR, "GS-WS01-CON-001", target_date="2026-12-01", date_basis="Provisional")
    m = t.metrics(pkg, dt.date(2026, 12, 5))
    assert m["excluded"] == 1 and m["applicable"] == m["total"] - 1
    assert m["overdue"] == 1


# ---------- workbook (formulas recalculated by LibreOffice when available)
def test_workbook_formulas_match_python(pkg, tmp_path):
    openpyxl = pytest.importorskip("openpyxl")
    edit(pkg, t.MRR, "GS-WS01-CON-005", status="Accepted", evidence_class="Accepted", evidence_reference="INSP-001",
         actual_completion_date="2026-12-10")
    out = tmp_path / "wb.xlsx"
    t.workbook(pkg, out)
    soffice = shutil.which("soffice")
    if not soffice:
        pytest.skip("LibreOffice not installed; formulas built but not recalculated")
    conv = tmp_path / "conv"
    subprocess.run([soffice, "--headless", "--convert-to", "xlsx", "--outdir", str(conv), str(out)],
                   check=True, capture_output=True, timeout=120)
    ws = openpyxl.load_workbook(conv / "wb.xlsx", data_only=True)["Dashboard"]
    vals = {ws.cell(r, 1).value: ws.cell(r, 2).value for r in range(5, 13)}
    m = t.metrics(pkg)
    assert vals["Applicable readiness requirements"] == m["applicable"]
    assert vals["Accepted"] == m["accepted"] == 1
    assert vals["Open"] == m["open"]
    assert vals["Open opening-blocker candidates"] == m["blockers_open"]


def test_cli_exit_codes(pkg):
    assert t.main(["validate", str(pkg)]) == 0
    edit(pkg, t.MRR, "GS-WS01-CON-001", status="Done")
    assert t.main(["validate", str(pkg)]) == 1
