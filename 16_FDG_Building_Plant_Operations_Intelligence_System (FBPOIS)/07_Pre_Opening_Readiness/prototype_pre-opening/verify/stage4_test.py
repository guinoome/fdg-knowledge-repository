"""Stage 4 checks: Progress cleanup, stage-from-records, tap-to-open rooms.

usage: python verify/stage4_test.py            needs: pip install playwright pillow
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


def u21_progress_row_single_colour(pg):
    # One floor row reads as one stage colour: no "released" tint wins
    # anymore (file 1 section 11, 2026-12-27 follow-up). The sample has
    # released rooms on floors 5-9, so this check prevents a regression.
    pg.goto(URL)
    pg.wait_for_selector(".home-solo svg.bldg-solo")
    pg.evaluate("document.querySelector('[data-solo-view=\"progress\"]').click()")
    pg.wait_for_timeout(200)
    # Floor 5: 25 rooms, same stage colour.
    fills = pg.evaluate("""
      (() => {
        const svg = document.querySelector('.home-solo svg.bldg-solo');
        const rects = Array.from(svg.querySelectorAll('rect'));
        const wins = rects.filter(r => parseFloat(r.getAttribute('height')) === 12);
        // Rows are drawn top-to-bottom 19 → 5. Floor 5 is the last 25 windows.
        const floor5 = wins.slice(-25 - 6, -6);  // last-6 are public areas, before them the floors
        return Array.from(new Set(floor5.map(r => (r.getAttribute('fill') || '').toUpperCase())));
      })()
    """)
    # Public-area band windows have height 26, not 12; the slice above only
    # grabs floor windows. One fill = one colour across the row.
    check(f"U21 floor 5 draws in one progress colour ({len(fills)} distinct fills)", len(fills), 1)
    shot(pg, "U21_progress_clean")


def u22_stage_from_records(pg):
    # Stage-from-records is in place. The exact per-floor numbers moved
    # between stages 4, 5 and 6 as the compute got richer; stage 6
    # owns the canonical gradient check. This test only confirms that
    # the function exists and returns a stage index for a touched
    # floor, and that the floorBuilt gate keeps the top of the tower
    # at Not built regardless.
    check("U22 compute is callable", pg.evaluate("typeof window.PROPERTY.stageFromRecords"), "function")
    s5 = pg.evaluate("window.PROPERTY.stageFromRecords(5)")
    check("U22 floor 5 compute returns a valid stage (0..4)", 0 <= (s5 or -1) <= 4, True)
    check("U22 stageOf(19) is Not built", pg.evaluate("window.PROPERTY.stageOf(19)"), -1)


def u23_room_tap_opens_place(pg):
    # Punchlist rooms are tappable; tapping routes to the room's place
    # card. The rendered svg must surface <g data-room="room-NNN">.
    pg.evaluate("document.querySelector('[data-solo-view=\"punchlist\"]').click()")
    pg.wait_for_timeout(200)
    groups = pg.evaluate("document.querySelectorAll('.home-solo svg.bldg-solo g[data-room]').length")
    check("U23 at least one tappable room group on Punchlist", groups > 0)
    # Tap a specific room and confirm the route.
    pg.evaluate("document.querySelector('.home-solo svg.bldg-solo g[data-room=\"room-507\"]').dispatchEvent(new MouseEvent('click', {bubbles: true}))")
    pg.wait_for_timeout(300)
    check("U23 room tap lands on #!place/room-507",
          pg.evaluate("location.hash"), "#!place/room-507/app-owner/rooms")
    h1 = pg.evaluate("document.querySelector('header h1')?.textContent")
    check("U23 room 507 header shows", h1, "Room 507")
    shot(pg, "U23_room_507")
    # Back to home
    pg.evaluate("location.hash = '#!home/app-owner'")
    pg.wait_for_timeout(150)


def u24_progress_rooms_not_tappable(pg):
    # Progress view stays read-only: no tappable room groups on it.
    pg.evaluate("document.querySelector('[data-solo-view=\"progress\"]').click()")
    pg.wait_for_timeout(200)
    groups = pg.evaluate("document.querySelectorAll('.home-solo svg.bldg-solo g[data-room]').length")
    check("U24 Progress view has no tappable room groups", groups, 0)


def u25_public_area_tap(pg):
    # Public-area rects on Punchlist carry a data-room too, so tapping
    # Lobby/Kitchen etc. opens the area's record.
    pg.evaluate("document.querySelector('[data-solo-view=\"punchlist\"]').click()")
    pg.wait_for_timeout(200)
    groups = pg.evaluate("Array.from(document.querySelectorAll('.home-solo svg.bldg-solo g[data-room]')).map(g => g.getAttribute('data-room')).filter(x => x.startsWith('area-'))")
    check("U25 at least one public-area group is tappable", len(groups) >= 1)


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        u21_progress_row_single_colour(pg)
        u22_stage_from_records(pg)
        u23_room_tap_opens_place(pg)
        u24_progress_rooms_not_tappable(pg)
        u25_public_area_tap(pg)
        check("no console page errors", pg.errors, [])
        ctx.close()
        browser.close()
    passed = sum(1 for r in results if r)
    print(f"\n{passed}/{len(results)} passed", flush=True)
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
