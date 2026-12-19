#!/usr/bin/env python3
"""Live contract test for a deployed google_sheets_sync.gs web app (Grand Summit pre-punchlist sync).

Sends the same requests the app sends to the real Google endpoint and checks every answer:
key handling, bad input, state sync, photos to Drive (no duplicates), latest-backup restore,
photo download. The tabs and the Drive folder are not visible to it: it lists what to confirm there.
It refuses to run against an endpoint whose latest backup holds anything but live-test or sample data.
Use a separate TEST sheet and deployment: after a run, the newest backup there is test data.

    python tools/pre-opening-readiness/gas_live_test.py --config <file outside the repository>
    python tools/pre-opening-readiness/gas_live_test.py --url <.../exec>     (key from GS_SYNC_KEY)

The config file holds two lines, URL=https://script.google.com/macros/s/<id>/exec and KEY=<sync key>.
It must live outside the repository (the test refuses one inside it). The key is never printed and the
URL is shortened in the output. Exit code: 0 pass, 1 a check failed, 2 not run (config or guard).
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import re
import secrets
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
UA = "gs-prepunch-live-test/1"


class NotRun(Exception):
    """Config or safety guard stopped the run before anything was written."""


class Endpoint:
    def __init__(self, url: str, key: str, timeout: float = 90):
        self.url, self.key, self.timeout = url, key, timeout

    def _open(self, req: urllib.request.Request) -> dict:
        # Google answers 302 to a one-time googleusercontent URL; urllib follows it as GET, like a browser.
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            text = r.read().decode("utf-8", "replace")
        try:
            return json.loads(text)
        except ValueError:
            raise RuntimeError("the URL did not answer with JSON; check it ends in /exec and the deployment's "
                               "'Who has access' is Anyone. First characters: " + " ".join(text[:80].split()))

    def get(self) -> dict:
        return self._open(urllib.request.Request(self.url, headers={"User-Agent": UA}))

    def raw(self, data: bytes) -> dict:
        return self._open(urllib.request.Request(self.url, data=data, method="POST",
                                                 headers={"Content-Type": "text/plain;charset=utf-8", "User-Agent": UA}))

    def call(self, body: dict, key: str | None = None) -> dict:
        return self.raw(json.dumps({**body, "key": self.key if key is None else key, "device": "live-test"}).encode("utf-8"))


TEST_AREAS = ("GS-AREA-LT-", "GS-AREA-SAMPLE-")


def holds_no_real_data(state) -> bool:
    """True when the endpoint's latest backup is empty, or every area and punch item in it is live-test or sample
    data. The content decides, not the `livetest` marker: a marker survives a restore onto a phone that then adds
    real work, and the next sync would carry it on top of that work."""
    if state is None:
        return True
    if not isinstance(state, dict):
        return False
    areas, punch = state.get("areas") or {}, state.get("punch") or []
    if not isinstance(areas, dict) or not isinstance(punch, list):
        return False
    return (all(str(a).startswith(TEST_AREAS) for a in areas)
            and all(isinstance(p, dict) and (p.get("sample") is True or str(p.get("id", "")).startswith("PL-LT-")) for p in punch))


def read_config(path: Path) -> tuple[str, str]:
    p = path.resolve()
    if p == REPO or REPO in p.parents:
        raise NotRun(f"config file is inside the repository ({p}); keep the URL and key outside it")
    vals = {}
    for line in p.read_text(encoding="utf-8-sig").splitlines():  # PowerShell 5.1 writes a BOM
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            vals[k.strip().upper()] = v.strip().strip('"').strip("'")
    if not vals.get("URL") or not vals.get("KEY"):
        raise NotRun("config file needs URL=... and KEY=... lines")
    return vals["URL"], vals["KEY"]


def short(url: str) -> str:
    """The URL with the deployment id cut to 6 characters and a Workspace domain hidden, for logs and evidence."""
    url = re.sub(r"/a/macros/[^/]+/", "/a/macros/…/", url, count=1)
    return re.sub(r"/s/([A-Za-z0-9_-]{6})[A-Za-z0-9_-]*", r"/s/\1…", url, count=1)


def check_url(url: str) -> str:
    url = url.strip()
    if not (url.startswith("https://") or re.match(r"^http://(127\.0\.0\.1|localhost)[:/]", url)):  # local protocol mock only
        raise NotRun("the URL must start with https:// - copy the whole Web app URL from Deploy > Manage deployments")
    return url


def run(ep: Endpoint, log=print) -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    run_id = now.strftime("%Y%m%d%H%M%S") + secrets.token_hex(3)  # unique even for two runs in one second
    photo_id = f"IMG-LT-{run_id}"
    jpeg = b"\xff\xd8\xff\xe0" + f"GS live test {run_id}".encode() + b"\xff\xd9"
    jpg = "data:image/jpeg;base64," + base64.b64encode(jpeg).decode()
    area = "GS-AREA-LT-HPR1"
    state = {"livetest": run_id, "cur": area, "rtypes": {}, "raised": {}, "seq": 1, "gseq": 0,
             "areas": {area: {"type": "HPR", "inspector": "Live test", "res": {"PPC-GEN-001": {"v": "Pass"},
                                                                             "PPC-HPR-014": {"v": "Fail", "note": "=HYPERLINK(\"x\")"}},
                              "remarks": [{"t": now.isoformat(), "text": "+live test remark", "photos": [photo_id]}]}},
             "punch": [{"id": "PL-LT-0001", "area": area, "cat": "B", "status": "Open", "desc": "-live test item", "photos": [photo_id], "after": []}]}
    tables = {"Areas": [["area_id", "type"], [area, "HPR"]],
              "Results": [["area_id", "check_id", "result", "note"], [area, "PPC-HPR-014", "Fail", "=HYPERLINK(\"x\")"], [area, "PPC-GEN-001", "Pass", "@risky"]],
              "Punchlist": [["punch_id", "description"], ["PL-LT-0001", "-live test item"]],
              "Remarks": [["area_id", "remark"], [area, "+live test remark"]],
              "RoomTypes": [["code", "name"]],
              "NotATab": [["must not be written"]]}
    saved1, saved2 = now.isoformat(timespec="milliseconds"), (now + dt.timedelta(seconds=1)).isoformat(timespec="milliseconds")
    results = []

    def check(name, fn):
        t = time.monotonic()
        try:
            detail = fn()
            ok = True
        except AssertionError as e:
            ok, detail = False, str(e) or "assertion failed"
        except (urllib.error.URLError, RuntimeError, TimeoutError, OSError) as e:
            ok, detail = False, f"{type(e).__name__}: {e}"
        secs = time.monotonic() - t
        results.append({"check": name, "ok": ok, "seconds": round(secs, 1), "detail": detail or ""})
        log(f"{'PASS' if ok else 'FAIL'}  {name}  ({secs:.1f} s){'  - ' + detail if detail else ''}")
        return ok

    def expect(cond, msg):
        if not cond:
            raise AssertionError(msg)

    # guard first: nothing is written unless the endpoint holds no real inspection data
    pulled = ep.call({"kind": "pull"})
    if pulled.get("error") == "wrong sync key":
        raise NotRun("the endpoint rejected the configured key (check KEY, or run newSyncKey again and copy the new one)")
    if not pulled.get("ok"):
        raise NotRun(f"the endpoint refused the first request: {pulled.get('error')}")
    if not holds_no_real_data(pulled.get("state")):
        raise NotRun("the endpoint's latest backup holds real inspection data; run this against a test sheet/deployment")
    log(f"guard: endpoint holds {'no backup yet' if pulled.get('state') is None else 'only test or sample data'}; run {run_id}")

    def g1():
        r = ep.get(); expect(r.get("ok") is True and r.get("app") == "gs-prepunch-sync", f"doGet answered {r}")
    def g2():
        r = ep.raw(b"{not json"); expect(r.get("error") == "bad request", f"got {r}")
    def g3():
        r = ep.call({"kind": "pull"}, key="wrong-" + run_id); expect(r.get("error") == "wrong sync key", f"got {r}")
    def g4():
        r = ep.call({"kind": "launch-missiles"}); expect(r.get("error") == "unknown request", f"got {r}")
    def g5():
        r = ep.call({"kind": "state", "saved": saved1}); expect(r.get("ok") is False and "no app data" in str(r.get("error")), f"got {r}")
    def g6():
        r = ep.call({"kind": "state", "saved": saved1, "tables": tables, "state": state})
        expect(r.get("ok") is True and isinstance(r.get("photos"), list), f"got {r}")
        expect(photo_id not in r["photos"], "photo listed before it was sent")
    def g7():
        r = ep.call({"kind": "photos", "photos": {photo_id: jpg, "../escape": jpg, f"IMG-PNG-{run_id}": "data:image/png;base64,AAAA"}})
        expect(r == {"ok": True, "saved": 1}, f"expected exactly 1 saved, got {r}")
    def g8():
        r = ep.call({"kind": "photos", "photos": {photo_id: jpg}}); expect(r.get("saved") == 0, f"duplicate photo saved again: {r}")
    def g9():
        r = ep.call({"kind": "state", "saved": saved2, "tables": tables, "state": state})
        expect(r.get("ok") is True and photo_id in r.get("photos", []), f"photo not listed after upload: {r.get('photos')}")
    def g10():
        r = ep.call({"kind": "pull"})
        expect(r.get("ok") is True and r.get("saved") == saved2, f"latest backup is {r.get('saved')}, expected {saved2}")
        expect(r.get("state") == state, "restored state differs from what was sent")
    def g11():
        r = ep.call({"kind": "photo", "id": photo_id}); expect(r.get("data") == jpg, "downloaded photo differs from the upload")
    def g12():
        r = ep.call({"kind": "photo", "id": "../../etc"}); expect(r.get("ok") is False and r.get("error") == "bad photo id", f"got {r}")
    def g13():
        r = ep.call({"kind": "photo", "id": f"IMG-NONE-{run_id}"}); expect(r.get("ok") is True and r.get("data") is None, f"got {r}")

    for name, fn in [("web app answers GET (doGet)", g1), ("malformed body refused", g2), ("wrong key refused", g3),
                     ("unknown request refused", g4), ("state without app data refused", g5),
                     ("state sync writes tabs and a Drive backup", g6), ("photo upload: valid saved, bad id and PNG ignored", g7),
                     ("same photo not stored twice", g8), ("photo listed on next sync", g9),
                     ("restore returns the latest backup exactly", g10), ("photo download matches upload", g11),
                     ("path-like photo id refused", g12), ("missing photo returns empty", g13)]:
        check(name, fn)

    passed = sum(r["ok"] for r in results)
    return {"run_id": run_id, "endpoint": short(ep.url), "when_utc": now.isoformat(timespec="seconds"),
            "passed": passed, "total": len(results), "checks": results,
            "verify_in_google": ["Results tab: notes '=HYPERLINK(\"x\")' and '@risky' show as text, not formulas",
                                 "no tab named NotATab was created",
                                 "SyncLog: two new rows, device 'live-test', 1 area, 1 punch item",
                                 f"Drive folder 'Grand Summit pre-punchlist backups': two new backup-*.json files and photos/{photo_id}.jpg"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, help="file outside the repository with URL= and KEY= lines")
    ap.add_argument("--url", help="web app /exec URL (key from the GS_SYNC_KEY environment variable)")
    ap.add_argument("--evidence", type=Path, help="write the result as JSON here (no key; URL shortened)")
    a = ap.parse_args(argv)
    try:
        if a.config:
            url, key = read_config(a.config)
        else:
            url, key = a.url or os.environ.get("GS_SYNC_URL", ""), os.environ.get("GS_SYNC_KEY", "")
            if not url or not key:
                raise NotRun("give --config FILE, or --url/GS_SYNC_URL plus GS_SYNC_KEY")
        url, key = check_url(url), key.strip()
        print(f"endpoint {short(url)}")
        result = run(Endpoint(url, key))
    except NotRun as e:
        print(f"NOT RUN: {e}", file=sys.stderr)
        return 2
    except (urllib.error.URLError, RuntimeError, OSError) as e:
        print(f"NOT RUN: could not reach the endpoint: {e}", file=sys.stderr)
        return 2
    print(f"\n{'LIVE TEST PASS' if result['passed'] == result['total'] else 'LIVE TEST FAIL'}: "
          f"{result['passed']}/{result['total']} checks, run {result['run_id']}")
    print("These checks cover the web app's answers. The tabs and Drive folder are not visible to this test; "
          "confirm in Google:\n  - " + "\n  - ".join(result["verify_in_google"]))
    if a.evidence:
        a.evidence.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0 if result["passed"] == result["total"] else 1


if __name__ == "__main__":
    sys.exit(main())
