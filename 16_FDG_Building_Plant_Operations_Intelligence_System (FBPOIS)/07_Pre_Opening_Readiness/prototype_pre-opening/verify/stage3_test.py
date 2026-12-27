"""Stage 3 checks: trimmed solo building, Progress vs Punchlist views, five construction stages.

usage: python verify/stage3_test.py            needs: pip install playwright pillow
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


def u15_switch_toggles_view(pg):
    # Progress is the default; Punchlist is reached by one tap with no hash change.
    pg.goto(URL)
    pg.wait_for_selector(".home-solo svg.bldg-solo")
    before_hash = pg.evaluate("location.hash")
    check("U15 Progress is the default view",
          pg.evaluate("document.querySelector('.home-solo').dataset.view"), "progress")
    pg.evaluate("document.querySelector('[data-solo-view=\"punchlist\"]').click()")
    pg.wait_for_timeout(200)
    check("U15 Punchlist opens from the switch",
          pg.evaluate("document.querySelector('.home-solo').dataset.view"), "punchlist")
    check("U15 Punchlist does not change the hash",
          pg.evaluate("location.hash"), before_hash)
    # Flip back.
    pg.evaluate("document.querySelector('[data-solo-view=\"progress\"]').click()")
    pg.wait_for_timeout(200)
    shot(pg, "U15_toggle_back")


def u16_trimmed_svg(pg):
    # The solo building drops Cooling, Lifts, Power, Water, Fire, Permits,
    # Team, Handover — the nine-cell grid carries them now (file 2 §2).
    html = pg.evaluate("document.querySelector('.home-solo svg.bldg-solo').outerHTML")
    banned = ["Cooling", "Lifts", "Power", "Water", "Fire", "Permits", "Team", "Handover"]
    hit = [w for w in banned if w in html]
    check("U16 solo SVG carries no removed-cell label", hit, [])


def u17_stage_palette(pg):
    # File 2 §4 publishes the six-shade progress palette. The sample
    # has floors across every stage, so every colour must appear in the
    # Progress-view SVG.
    pg.evaluate("document.querySelector('[data-solo-view=\"progress\"]').click()")
    pg.wait_for_timeout(200)
    html = pg.evaluate("document.querySelector('.home-solo svg.bldg-solo').outerHTML").upper()
    # #2C171B (Not built) · #5A3036 (Services in) · #8A7A76 (Closed up)
    # · #8CC4E8 (Finishes) · #F0A63A (Fittings) · #FFE9BF (Clean)
    for hx in ["#2C171B", "#5A3036", "#8A7A76", "#8CC4E8", "#F0A63A", "#FFE9BF"]:
        check(f"U17 progress palette carries {hx}", hx in html)
    # Per-floor count on the right (e.g. "0/25", "4/25", "10/25").
    text = pg.evaluate("document.querySelector('.home-solo svg.bldg-solo').textContent")
    check("U17 floor count 0/25 visible", "0/25" in text)
    check("U17 floor count N/7 visible for the penthouse", "/7" in text)


def u18_punchlist_markers(pg):
    # Punchlist view uses the six punchlist states. Rooms with an open
    # critical snag paint as the stop colour #FF4B4B with a white outline
    # (file 2 §4). The sample seeds at least one such room.
    pg.evaluate("document.querySelector('[data-solo-view=\"punchlist\"]').click()")
    pg.wait_for_timeout(200)
    html = pg.evaluate("document.querySelector('.home-solo svg.bldg-solo').outerHTML")
    check("U18 punchlist carries the Safety red", "#FF4B4B" in html)
    whites = pg.evaluate("document.querySelectorAll('.home-solo svg rect[stroke=\"#FFFFFF\"]').length")
    check("U18 at least one white outline sits over a Safety room", whites >= 1)
    shot(pg, "U18_punchlist")
    # Restore
    pg.evaluate("document.querySelector('[data-solo-view=\"progress\"]').click()")


def u19_show_users_true_keeps_full(pg):
    # SHOW_USERS=true path still renders the untrimmed building for
    # the Chief Engineer home. Nothing in stage 3 breaks the old flow.
    pg.evaluate("""
      window.SHOW_USERS = true;
      window.DB.signOut();
      const chief = window.PEOPLE.find(p => p.position === 'chief-engineer');
      window.DB.signIn(chief.id);
      location.hash = '#!home/chief-engineer';
    """)
    pg.wait_for_timeout(350)
    full = pg.evaluate("document.querySelectorAll('svg.bldg:not(.bldg-solo)').length")
    check("U19 SHOW_USERS=true still draws the full building", full, 1)
    # Restore
    pg.evaluate("""
      window.SHOW_USERS = false;
      window.DB.signIn('u-owner');
      location.hash = '#!home/app-owner';
    """)
    pg.wait_for_timeout(200)


def u20_stages_match_sample(pg):
    # PROPERTY.stageOf(floor) returns -1..4. The sample mirrors the
    # founder's "20 days to 2 floors": low floors are near done, 19 is bare.
    floor5 = pg.evaluate("window.PROPERTY.stageOf(5)")
    floor19 = pg.evaluate("window.PROPERTY.stageOf(19)")
    check("U20 floor 5 is Clean", floor5, 4)
    check("U20 floor 19 is Not built", floor19, -1)


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        u15_switch_toggles_view(pg)
        u16_trimmed_svg(pg)
        u17_stage_palette(pg)
        u18_punchlist_markers(pg)
        u19_show_users_true_keeps_full(pg)
        u20_stages_match_sample(pg)
        check("no console page errors", pg.errors, [])
        ctx.close()
        browser.close()
    passed = sum(1 for r in results if r)
    print(f"\n{passed}/{len(results)} passed", flush=True)
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
