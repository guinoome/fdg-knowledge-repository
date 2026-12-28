"""Stage 5 checks: richer stage-from-records and tap-a-floor-to-focus.

usage: python verify/stage5_test.py            needs: pip install playwright pillow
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


def u26_majority_rule(pg):
    # Stage from records uses the majority rule across room signals:
    # the highest stage reached by more than half the rooms.
    pg.goto(URL)
    pg.wait_for_selector(".home-solo svg.bldg-solo")
    # Floors 5-7 in the sample read as Clean because the released
    # majority (19/25, 22/25, 18/25) sits at stage 4.
    check("U26 floor 6 Clean from records", pg.evaluate("window.PROPERTY.stageFromRecords(6)"), 4)
    check("U26 floor 7 Clean from records", pg.evaluate("window.PROPERTY.stageFromRecords(7)"), 4)
    # Floor 8 reads Fittings: stage 6 seeds 10 Complete punchlists on
    # the un-released rooms, so 10 released (stage 4) + 10 Complete
    # (stage 3) = 20 at stage >= 3, a clear majority of 25.
    check("U26 floor 8 Fittings from records", pg.evaluate("window.PROPERTY.stageFromRecords(8)"), 3)


def u27_not_built_sticky(pg):
    # Not built is sticky: a floor the seed marks -1 stays -1 even when
    # records show every room at Inspection Required (stage 1). The
    # schedule leads until the records contradict it strongly.
    for fl in (17, 18, 19):
        check(f"U27 floor {fl} stays Not built", pg.evaluate(f"window.PROPERTY.stageOf({fl})"), -1)
    # A computed 1 does not override the seed's -1.
    # Stage 7 (2026-12-27): rooms carry their own constructionStage.
    # A Not-built floor's rooms are seeded at 0, so stageFromRecords(19)
    # now reads 0 — the old `IR → 1` default is gone. floorBuilt still
    # forces the Not-built reading at the Progress view.
    check("U27 stageFromRecords(19) reads Services in",
          pg.evaluate("window.PROPERTY.stageFromRecords(19)"), 0)


def u28_floor_tap_opens_floors(pg):
    # Tap the floor-7 label on the home and land on the floors screen
    # with the floor-7 section scrolled into view (stage 5).
    pg.evaluate("document.querySelector('.home-solo svg.bldg-solo g[data-floor-goto=\"7\"]').dispatchEvent(new MouseEvent('click', {bubbles:true}))")
    pg.wait_for_timeout(300)
    check("U28 floor tap routes to floors screen",
          pg.evaluate("location.hash"), "#!floors/app-owner")
    # Stage 6 replaced the h2 inside the floor-head button with a span
    # that carries role=heading. The anchor is the section id; the title
    # text lives in .floor-title.
    check("U28 floor-7 anchor exists",
          pg.evaluate("document.getElementById('floor-7')?.querySelector('.floor-title')?.textContent"), "Floor 7")
    # The section is within the viewport after the scroll.
    in_view = pg.evaluate(
        "(() => { const r = document.getElementById('floor-7').getBoundingClientRect(); return r.top < window.innerHeight && r.bottom > 0; })()"
    )
    check("U28 floor-7 section is in view", in_view, True)
    shot(pg, "U28_floors_focus_7")


def u29_floor_tap_hit_box(pg):
    # The floor number label carries a transparent hit rect so a thumb
    # can land on the one-digit label without missing.
    pg.goto(URL)
    pg.wait_for_selector(".home-solo svg.bldg-solo")
    count = pg.evaluate("document.querySelectorAll('.home-solo svg.bldg-solo g[data-floor-goto] rect[fill=\"transparent\"]').length")
    check("U29 every floor label has a transparent hit rect", count, 15)


def u30_punch_room_tap_still_works(pg):
    # Regression: stage 4's tap-to-open rooms on Punchlist still works.
    pg.evaluate("document.querySelector('[data-solo-view=\"punchlist\"]').click()")
    pg.wait_for_timeout(200)
    pg.evaluate("document.querySelector('.home-solo svg.bldg-solo g[data-room=\"room-501\"]').dispatchEvent(new MouseEvent('click', {bubbles: true}))")
    pg.wait_for_timeout(300)
    check("U30 room tap still routes to #!place/room-501",
          pg.evaluate("location.hash"), "#!place/room-501/app-owner/rooms")


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        u26_majority_rule(pg)
        u27_not_built_sticky(pg)
        u28_floor_tap_opens_floors(pg)
        u29_floor_tap_hit_box(pg)
        u30_punch_room_tap_still_works(pg)
        check("no console page errors", pg.errors, [])
        ctx.close()
        browser.close()
    passed = sum(1 for r in results if r)
    print(f"\n{passed}/{len(results)} passed", flush=True)
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
