"""Stage 6 checks: floorBuilt flag, seeded punchlists, focus-first floors screen.

usage: python verify/stage6_test.py            needs: pip install playwright pillow
"""
import http.server
import os
import pathlib
import sys
import threading

from playwright.sync_api import sync_playwright

NEW = pathlib.Path(__file__).resolve().parent.parent
SHOTS = os.environ.get("SHOTS")
results = []


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(NEW), **k)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{server.server_port}/"


def check(name, got, want=True):
    ok = got == want
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n     got  {got!r}\n     want {want!r}"), flush=True)


def shot(pg, name, full=False):
    if SHOTS:
        pg.wait_for_timeout(250)
        pg.screenshot(path=f"{SHOTS}/{name}.png", full_page=full)


def u31_floor_built_flag(pg):
    # The sticky -1 is gone. PROPERTY.floorBuilt(floor) is what keeps
    # floors 17-19 at Not built; floors 5-16 are built.
    pg.goto(URL)
    pg.wait_for_selector(".home-solo svg.bldg-solo")
    for fl in (5, 10, 16):
        check(f"U31 floor {fl} is built", pg.evaluate(f"window.PROPERTY.floorBuilt({fl})"), True)
    for fl in (17, 18, 19):
        check(f"U31 floor {fl} is not built", pg.evaluate(f"window.PROPERTY.floorBuilt({fl})"), False)
    # stageOf still returns -1 for those: floorBuilt is the hard gate.
    # Stage 7 (2026-12-27) seeded a per-room constructionStage, so a
    # Not-built floor's rooms sit at 0 (Services in) and the compute
    # reads 0 — the old `IR → 1` default is gone.
    check("U31 stageOf(17) returns Not built", pg.evaluate("window.PROPERTY.stageOf(17)"), -1)
    check("U31 stageFromRecords(17) reads Services in",
          pg.evaluate("window.PROPERTY.stageFromRecords(17)"), 0)


def u32_seeded_punchlists(pg):
    # The seed adds 10 Complete on floor 8, 5 Complete + 10 In-progress
    # on floor 9, and 13 In-progress on floor 10. The counts matter for
    # the stage compute, so lock them in.
    pls = pg.evaluate("""
      (() => {
        const all = window.DB.of('punchlist');
        const g = f => all.filter(p => p.roomId.startsWith('room-' + f)).reduce((o,p)=>{o[p.state]=(o[p.state]||0)+1;return o;},{});
        return {total: all.length, f8: g(8), f9: g(9), f10: g(10), f11: g(11)};
      })()
    """)
    check("U32 total seeded punchlists", pls["total"], 38)
    check("U32 floor 8 has 10 Complete", pls["f8"], {"Complete": 10})
    check("U32 floor 9 has 5 Complete + 10 In-progress", pls["f9"], {"Complete": 5, "In progress": 10})
    check("U32 floor 10 has 13 In-progress", pls["f10"], {"In progress": 13})
    check("U32 floor 11 has none", pls["f11"], {})


def u33_sample_gradient(pg):
    # The seeded punchlists push the Progress picture into a real
    # gradient. Lock the expected stage per floor: Clean through
    # Services in down the tower, and Not built on the top three.
    expected = {5: 4, 6: 4, 7: 4, 8: 3, 9: 2, 10: 2, 11: 1, 12: 1, 13: 1,
                14: 0, 15: 0, 16: 0, 17: -1, 18: -1, 19: -1}
    got = {int(k): pg.evaluate(f"window.PROPERTY.stageOf({k})") for k in expected}
    check("U33 the full tower gradient matches", got, expected)


def u34_services_in_from_records(pg):
    # Floors 14-16 are at Services in. Stage 7 moved the baseline into
    # each room's constructionStage, so the compute reads Services in
    # (0) straight from the records — no sticky-seed fallback needed.
    for fl in (14, 15, 16):
        check(f"U34 floor {fl} compute is Services in",
              pg.evaluate(f"window.PROPERTY.stageFromRecords({fl})"), 0)
        check(f"U34 floor {fl} stageOf matches the compute",
              pg.evaluate(f"window.PROPERTY.stageOf({fl})"), 0)


def u35_punchlist_view_reflects_records(pg):
    # Rooms with a Complete punchlist show as Verify on Punchlist view;
    # rooms with an In-progress punchlist show as Open. This is the
    # per-room visual that answers "what are we waiting on here".
    pg.evaluate("document.querySelector('[data-solo-view=\"punchlist\"]').click()")
    pg.wait_for_timeout(200)
    # Floor 10 room 03 was seeded with an In-progress punchlist; it
    # should read as 'open'.
    state = pg.evaluate(
        "(() => { const r = document.querySelector('.home-solo svg.bldg-solo g[data-room=\"room-1003\"]'); "
        "return r && r.getAttribute('aria-label'); })()"
    )
    check("U35 room-1003 Punchlist label carries 'open'",
          "open" in (state or "").lower(), True)
    # Floor 8 room 13 was seeded with a Complete punchlist (room 812 is
    # also Complete-seeded but carries the sample's one open critical
    # snag, so it wins as Safety; the test picks the next one).
    state2 = pg.evaluate(
        "(() => { const r = document.querySelector('.home-solo svg.bldg-solo g[data-room=\"room-813\"]'); "
        "return r && r.getAttribute('aria-label'); })()"
    )
    check("U35 room-813 Punchlist label carries 'verify'",
          "verify" in (state2 or "").lower(), True)
    # Safety still wins over Complete punchlist (room-812 carries the
    # sample's open critical snag).
    state3 = pg.evaluate(
        "(() => { const r = document.querySelector('.home-solo svg.bldg-solo g[data-room=\"room-812\"]'); "
        "return r && r.getAttribute('aria-label'); })()"
    )
    check("U35 safety wins over Complete punchlist on room-812",
          "safety" in (state3 or "").lower(), True)


def u36_focus_mode_one_floor(pg):
    # Only one floor's grid is drawn at a time on the floors screen;
    # others are collapsed to a one-line header.
    pg.goto(URL + "#!floors/app-owner")
    pg.wait_for_selector(".floors-screen")
    pg.wait_for_timeout(300)
    expanded = pg.evaluate("document.querySelectorAll('.floor.is-focus svg.floor-grid').length")
    collapsed = pg.evaluate("document.querySelectorAll('.floor.is-collapsed').length")
    check("U36 exactly one floor is expanded", expanded, 1)
    # 15 floors, one focused, 14 collapsed.
    check("U36 the other fourteen floors are collapsed", collapsed, 14)
    shot(pg, "U36_floors_focus")


def u37_tap_a_header_switches_focus(pg):
    # Tap-to-switch: the tapped floor expands, the previous focus
    # collapses. Showing "nothing" is not a useful state, so a second
    # tap on the already-focused row stays focused.
    pg.evaluate("document.querySelector('.floor#floor-9 .floor-head').dispatchEvent(new MouseEvent('click', {bubbles: true}))")
    pg.wait_for_timeout(300)
    focused = pg.evaluate("document.querySelector('.floor.is-focus')?.id")
    check("U37 tap a floor header makes it the focus", focused, "floor-9")
    pg.evaluate("document.querySelector('.floor#floor-11 .floor-head').dispatchEvent(new MouseEvent('click', {bubbles: true}))")
    pg.wait_for_timeout(300)
    check("U37 another tap switches to the new floor",
          pg.evaluate("document.querySelector('.floor.is-focus')?.id"), "floor-11")
    check("U37 only one floor stays expanded after switching",
          pg.evaluate("document.querySelectorAll('.floor.is-focus').length"), 1)


def u38_header_shows_stage_label(pg):
    # The collapsed header carries the stage label so the user can read
    # the whole tower's state without expanding anything.
    text = pg.evaluate("document.querySelector('.floor#floor-16 .floor-sub')?.textContent")
    check("U38 floor 16 header reads 'Services in'", "Services in" in (text or ""), True)
    text2 = pg.evaluate("document.querySelector('.floor#floor-17 .floor-sub')?.textContent")
    check("U38 floor 17 header reads 'Not built'", "Not built" in (text2 or ""), True)


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        u31_floor_built_flag(pg)
        u32_seeded_punchlists(pg)
        u33_sample_gradient(pg)
        u34_services_in_from_records(pg)
        u35_punchlist_view_reflects_records(pg)
        u36_focus_mode_one_floor(pg)
        u37_tap_a_header_switches_focus(pg)
        u38_header_shows_stage_label(pg)
        check("no console page errors", pg.errors, [])
        ctx.close()
        browser.close()
    passed = sum(1 for r in results if r)
    print(f"\n{passed}/{len(results)} passed", flush=True)
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
