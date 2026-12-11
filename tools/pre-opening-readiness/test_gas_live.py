"""Proves gas_live_test.py against gas_mock_server.js (the real google_sheets_sync.gs behind Google's
302-redirect pattern) before anyone points it at a live Google account. Needs node; skipped without it."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gas_live_test as glt  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")


@pytest.fixture()
def mock():
    p = subprocess.Popen(["node", str(HERE / "gas_mock_server.js"), "0"], stdout=subprocess.PIPE, text=True)
    try:
        info = json.loads(p.stdout.readline())
        yield info
    finally:
        p.terminate()
        p.wait(timeout=10)


def test_live_harness_passes_against_protocol_mock(mock, monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("GS_SYNC_KEY", mock["key"])
    ev = tmp_path / "evidence.json"
    assert glt.main(["--url", mock["url"], "--evidence", str(ev)]) == 0
    out = capsys.readouterr().out
    assert "LIVE TEST PASS: 13/13" in out
    assert mock["key"] not in out and mock["key"] not in ev.read_text()  # key never printed or stored
    data = json.loads(ev.read_text())
    assert data["passed"] == data["total"] == 13
    # a second run on the same endpoint is allowed: the latest backup is the previous live test
    assert glt.main(["--url", mock["url"]]) == 0


def test_guard_refuses_endpoint_with_real_data(mock, monkeypatch, capsys):
    ep = glt.Endpoint(mock["url"], mock["key"])
    real = {"cur": "GS-AREA-L05-0501", "areas": {"GS-AREA-L05-0501": {"res": {}}}, "punch": []}
    assert ep.call({"kind": "state", "saved": "2026-12-01T00:00:00.000Z", "tables": {}, "state": real})["ok"]
    monkeypatch.setenv("GS_SYNC_KEY", mock["key"])
    assert glt.main(["--url", mock["url"]]) == 2
    assert "real inspection data" in capsys.readouterr().err
    assert ep.call({"kind": "pull"})["state"] == real  # nothing was overwritten


def test_wrong_configured_key_is_not_run(mock, monkeypatch, capsys):
    monkeypatch.setenv("GS_SYNC_KEY", "aaaa-bbbb-cccc-dddd-eeee-ffff")
    assert glt.main(["--url", mock["url"]]) == 2
    assert "rejected the configured key" in capsys.readouterr().err


def test_config_inside_repository_refused(tmp_path, capsys):
    inside = HERE / "gs-sync-test.env"  # not created: the path check comes first
    assert glt.main(["--config", str(inside)]) == 2
    assert "inside the repository" in capsys.readouterr().err
    outside = tmp_path / "gs.env"
    outside.write_text("# test endpoint\nURL=https://example.invalid/macros/s/x/exec\n", encoding="utf-8")
    assert glt.main(["--config", str(outside)]) == 2  # KEY line missing


@pytest.mark.parametrize("state,ok", [
    (None, True),
    ({"livetest": "20261201", "areas": {"GS-AREA-LT-HPR1": {}}, "punch": [{"id": "PL-LT-0001"}]}, True),
    ({"areas": {"GS-AREA-SAMPLE-0501": {}}, "punch": [{"id": "S-1", "sample": True}]}, True),
    ({"areas": {"GS-AREA-SAMPLE-0501": {}, "GS-AREA-L05-0502": {}}, "punch": []}, False),
    ({"areas": {"GS-AREA-SAMPLE-0501": {}}, "punch": [{"id": "PL-0001"}]}, False),
    # a restored test state that a phone then added real work to: the marker must not let it through
    ({"livetest": "20261201", "areas": {"GS-AREA-LT-HPR1": {}, "GS-AREA-L05-0501": {}}, "punch": []}, False),
    ({"livetest": "20261201", "areas": {"GS-AREA-LT-HPR1": {}}, "punch": [{"id": "PL-0002"}]}, False),
    ("not a state", False),
    ({"areas": ["GS-AREA-LT-1"], "punch": []}, False),
])
def test_guard_classifies_backups(state, ok):
    assert glt.holds_no_real_data(state) is ok


def test_guard_refuses_restored_test_state_with_real_work(mock, monkeypatch, capsys):
    ep = glt.Endpoint(mock["url"], mock["key"])
    mixed = {"livetest": "x", "cur": "GS-AREA-L05-0501", "areas": {"GS-AREA-LT-HPR1": {}, "GS-AREA-L05-0501": {"res": {}}}, "punch": []}
    assert ep.call({"kind": "state", "saved": "2026-12-01T00:00:00.000Z", "tables": {}, "state": mixed})["ok"]
    monkeypatch.setenv("GS_SYNC_KEY", mock["key"])
    assert glt.main(["--url", mock["url"]]) == 2
    assert "real inspection data" in capsys.readouterr().err


def test_config_with_bom_and_spaces_is_read(mock, tmp_path, capsys):
    cfg = tmp_path / "gs.env"
    cfg.write_text(f"﻿URL={mock['url']}\nKEY=  {mock['key']}  \n", encoding="utf-8")  # PowerShell 5.1 style
    assert glt.main(["--config", str(cfg)]) == 0
    assert mock["key"] not in capsys.readouterr().out


def test_url_must_be_https_and_is_shortened(monkeypatch, capsys):
    monkeypatch.setenv("GS_SYNC_KEY", "aaaa-bbbb-cccc-dddd-eeee-ffff")
    assert glt.main(["--url", "script.google.com/macros/s/AKfycbXYZ123456/exec"]) == 2
    assert "https://" in capsys.readouterr().err
    assert glt.short("https://script.google.com/macros/s/AKfycbXYZ123456/exec") == "https://script.google.com/macros/s/AKfycb…/exec"
    ws = glt.short("https://script.google.com/a/macros/example.org/s/AKfycbXYZ123456/exec")
    assert ws == "https://script.google.com/a/macros/…/s/AKfycb…/exec" and "example.org" not in ws
