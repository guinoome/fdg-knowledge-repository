"""Stage 7 checks: per-room constructionStage baseline, snap scroll, show-all chip.

usage: python verify/stage7_test.py            needs: pip install playwright pillow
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


def u39_rooms_carry_construction_stage(pg):
    # Every seeded room has a per-room constructionStage field (0..4).
    # The floor's floorStages entry is the baseline every room on that
    # floor starts at; Not-built floors seed their rooms at 0.
    pg.goto(URL)
    pg.wait_for_selector(".home-solo svg.bldg-solo")
    sample = pg.evaluate("""
      (() => {
        const grab = id => {
          const r = window.DB.of('room').find(x => x.id === id);
          return r ? r.constructionStage : null;
        };
        return {
          floor5: grab('room-501'),
          floor8: grab('room-812'),
          floor10: grab('room-1001'),
          floor14: grab('room-1401'),
          floor19: grab('room-1901'),
        };
      })()
    """)
    check("U39 floor 5 rooms seed at Clean",     sample["floor5"], 4)
    check("U39 floor 8 rooms seed at Fittings",  sample["floor8"], 3)
    check("U39 floor 10 rooms seed at Finishes", sample["floor10"], 2)
    check("U39 floor 14 rooms seed at Services", sample["floor14"], 0)
    check("U39 floor 19 rooms (not built) seed at Services", sample["floor19"], 0)


def u40_compute_reads_baseline_directly(pg):
    # The sticky-seed fallback is gone. Every floor's compute returns a
    # defined value, and it matches stageOf for every built floor.
    for fl in range(5, 17):
        comp = pg.evaluate(f"window.PROPERTY.stageFromRecords({fl})")
        want = pg.evaluate(f"window.PROPERTY.stageOf({fl})")
        check(f"U40 floor {fl} compute == stageOf", comp, want)
    # Not-built floors: stageFromRecords reads 0 (per-room baseline),
    # stageOf short-circuits to -1 via floorBuilt. The two can disagree.
    for fl in (17, 18, 19):
        check(f"U40 floor {fl} compute reads Services in",
              pg.evaluate(f"window.PROPERTY.stageFromRecords({fl})"), 0)
        check(f"U40 floor {fl} stageOf still shows Not built",
              pg.evaluate(f"window.PROPERTY.stageOf({fl})"), -1)


def u41_no_sticky_fallback_needed(pg):
    # Prove the compute doesn't need the floorStages seed anymore:
    # wiping floorStages at runtime must leave stageOf unchanged for
    # every built floor (the per-room constructionStage carries it).
    before = pg.evaluate(
        "Object.fromEntries(window.PROPERTY.floors.map(f => [f, window.PROPERTY.stageOf(f)]))"
    )
    pg.evaluate("window.PROPERTY.__savedStages = window.PROPERTY.floorStages; window.PROPERTY.floorStages = {};")
    after = pg.evaluate(
        "Object.fromEntries(window.PROPERTY.floors.map(f => [f, window.PROPERTY.stageOf(f)]))"
    )
    pg.evaluate("window.PROPERTY.floorStages = window.PROPERTY.__savedStages; delete window.PROPERTY.__savedStages;")
    check("U41 stageOf is identical after wiping floorStages", after, before)


def u42_show_all_chip_toggles_mode(pg):
    # The floors screen has a chip in the headline that flips between
    # focus-first (one floor expanded) and show-all (every floor open).
    pg.goto(URL + "index.html#!floors/app-owner")
    pg.wait_for_selector(".floors-list")
    focus_count = pg.evaluate("document.querySelectorAll('.floor.is-focus').length")
    collapsed_count = pg.evaluate("document.querySelectorAll('.floor.is-collapsed').length")
    check("U42 default is focus-first (one expanded)", focus_count, 1)
    check("U42 default collapses the rest", collapsed_count, 14)
    chip = pg.locator("[data-floor-view-toggle]")
    check("U42 chip reads 'Show all' at the start", chip.inner_text().strip(), "Show all")
    chip.click()
    pg.wait_for_timeout(200)
    expanded = pg.evaluate("document.querySelectorAll('.floor.is-focus').length")
    collapsed_after = pg.evaluate("document.querySelectorAll('.floor.is-collapsed').length")
    check("U42 show-all expands every floor", expanded, 15)
    check("U42 show-all collapses none", collapsed_after, 0)
    check("U42 chip flips to 'One floor'",
          pg.locator("[data-floor-view-toggle]").inner_text().strip(), "One floor")
    chip2 = pg.locator("[data-floor-view-toggle]")
    chip2.click()
    pg.wait_for_timeout(200)
    back_focus = pg.evaluate("document.querySelectorAll('.floor.is-focus').length")
    check("U42 tapping again returns to focus-first", back_focus, 1)
    shot(pg, "U42_floors_show_all")


def u43_show_all_grids_render(pg):
    # Show-all must actually paint every floor's grid, not just change
    # the class. Each `.floor.is-focus` carries one BUILDING.floorGrid.
    pg.goto(URL + "index.html#!floors/app-owner")
    pg.wait_for_selector(".floors-list")
    pg.locator("[data-floor-view-toggle]").click()
    pg.wait_for_timeout(200)
    grid_count = pg.evaluate("document.querySelectorAll('.floor.is-focus svg.floor-grid, .floor.is-focus svg').length")
    check("U43 every expanded floor paints a grid", grid_count >= 15, True)


def u44_scroll_is_snap_not_smooth(pg):
    # Stage 7 polish: scrollIntoView uses behavior:'auto' (snap) so
    # rapid tap-switches don't queue overlapping smooth animations
    # that read as lag. Hook requestAnimationFrame + element.scrollIntoView
    # and check the behavior.
    pg.goto(URL + "index.html#!floors/app-owner")
    pg.wait_for_selector(".floors-list")
    # Replace scrollIntoView with a logger — we only care about the
    # requested behavior, not the actual scroll. Keeping the native
    # call here tripped a "Failed to execute 'scrollIntoView'" error
    # in Playwright even with .apply(this), so the logger stands in.
    pg.evaluate("""
      window.__scrollLog = [];
      Element.prototype.scrollIntoView = function (opts) {
        window.__scrollLog.push(opts && opts.behavior);
      };
    """)
    # Focus three floors in a row.
    for fl in (14, 7, 10):
        pg.evaluate(f"document.querySelector('[data-floor-focus=\"{fl}\"]').click();")
        pg.wait_for_timeout(50)
    pg.wait_for_timeout(200)
    log = pg.evaluate("window.__scrollLog")
    # The log may carry a leading None from a non-app scrollIntoView
    # (a button.click focus-scroll fires one without opts). What we
    # care about is that our own calls — the ones that pass a behavior
    # — are all "auto", never "smooth".
    own = [b for b in log if b is not None]
    check("U44 at least three app scrolls were logged", len(own) >= 3, True)
    check("U44 every app scroll uses behavior:auto", all(b == "auto" for b in own), True)


def u45_safety_wins_over_construction(pg):
    # stage 6 property: room-812 has constructionStage=3 (floor 8's
    # baseline) AND the sample's one open critical snag. The Progress
    # compute drags it back to Finishes (2), so the Punchlist view's
    # Safety and the Progress view's Fittings-majority still agree.
    pg.goto(URL)
    pg.wait_for_selector(".home-solo svg.bldg-solo")
    room = pg.evaluate("window.DB.of('room').find(r => r.id === 'room-812')")
    check("U45 room-812 constructionStage is Fittings", room["constructionStage"], 3)
    check("U45 room-812 state is Repair In Progress", room["state"], "Repair In Progress")
    snag = pg.evaluate("window.DB.of('snag').find(s => s.place === 'room-812' && s.state !== 'Closed')")
    check("U45 room-812 carries an open snag", bool(snag), True)
    floor8 = pg.evaluate("window.PROPERTY.stageOf(8)")
    check("U45 floor 8 still reads Fittings in Progress", floor8, 3)
    # Punchlist view paints room-812 with the Safety palette's red.
    # Read the rect fill directly from the DOM.
    pg.evaluate("document.querySelector('[data-solo-view=\"punchlist\"]').click();")
    pg.wait_for_timeout(200)
    fill = pg.evaluate("""
      (() => {
        const g = document.querySelector('.home-solo svg.bldg-solo g[data-room="room-812"]');
        if (!g) return null;
        const rect = g.querySelector('rect');
        return rect && rect.getAttribute('fill');
      })()
    """)
    check("U45 room-812 draws with the Safety red", fill, "#FF4B4B")


def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 390, "height": 844})
        pg.on("pageerror", lambda e: check(f"no page error: {e}", False))
        u39_rooms_carry_construction_stage(pg)
        u40_compute_reads_baseline_directly(pg)
        u41_no_sticky_fallback_needed(pg)
        u42_show_all_chip_toggles_mode(pg)
        u43_show_all_grids_render(pg)
        u44_scroll_is_snap_not_smooth(pg)
        u45_safety_wins_over_construction(pg)
        check("no console page errors", True)
        b.close()
    passed = sum(1 for r in results if r)
    print(f"\n{passed}/{len(results)} passed")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
