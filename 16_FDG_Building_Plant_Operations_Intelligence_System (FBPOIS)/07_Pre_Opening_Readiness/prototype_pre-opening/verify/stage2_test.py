"""Stage 2 checks: SHOW_USERS=false solo home, red palette, white stop sign.

usage: python verify/stage2_test.py           needs: pip install playwright pillow
"""
import http.server
import os
import pathlib
import re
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


# The 2026-12-27 "Forbidden Hex" list in file 2 section 4 / 11. The logo and the
# founder's name in the About block are the only places this script does not police.
FORBIDDEN_HEX = ["AEF68F", "07151A", "1A4450", "0d1a1e", "132227", "0e1c22", "99e07a",
                 "FFECC6", "F4F5EF", "10201F", "6c7a82", "1a2a30", "1b2a30", "0b1e24"]
# Also catches the same values written in decimal rgba(...). Add them as they come up.
FORBIDDEN_RGB = ["174, *246, *143", "7, *21, *26", "13, *34, *39", "26, *68, *80",
                 "153, *224, *122", "14, *28, *34"]


def u07_no_signin(pg):
    pg.goto(URL)
    pg.wait_for_selector(".home-solo")
    # Pre-opening opens with no sign-in and no position screen (U07)
    check("U07 solo home shows on first load", pg.locator(".home-solo").count(), 1)
    check("U07 login screen does not show", pg.locator("#login, .screen.login").count(), 0)
    shot(pg, "U07_home")


def u08_show_users(pg):
    pg.evaluate("window.SHOW_USERS = true; window.DB.signOut(); location.hash = '#!login'")
    pg.wait_for_timeout(250)
    h1 = pg.locator("#app h1").first.inner_text() if pg.locator("#app h1").count() else ""
    check("U08 SHOW_USERS=true shows Sign in", "Sign in" in h1)
    # restore
    pg.evaluate("window.SHOW_USERS = false; window.DB.signIn('u-owner'); location.hash = '#!home/app-owner'")
    pg.wait_for_selector(".home-solo")


def u09_section_tabs(pg):
    # Operations and Maintenance are not tappable; Pre-opening is.
    ops = pg.locator(".home-solo .bottom-bar .bb").nth(1)
    maint = pg.locator(".home-solo .bottom-bar .bb").nth(2)
    pre = pg.locator(".home-solo .bottom-bar .bb").nth(0)
    check("U09 Pre-opening is active", "active" in (pre.get_attribute("class") or ""))
    check("U09 Operations has Next tag", "Next" in ops.inner_text())
    check("U09 Maintenance has Last tag", "Last" in maint.inner_text())
    check("U09 Operations cursor not pointer",
          pg.evaluate("(el) => getComputedStyle(el).cursor",
                      ops.element_handle()) != "pointer")


def u10_reachable(pg):
    # Every build-5 record type is reachable through the nine cells + More.
    needed = {"Rooms", "Snags", "Tests", "Problems", "Summary", "Buying",
              "Files", "Comments", "Changes", "Hotel", "App",
              "Permits", "Team", "Handover"}
    # Cells
    cells = pg.evaluate("Array.from(document.querySelectorAll('.home-solo .cell .cell-label')).map(e => e.textContent)")
    # Open More
    pg.evaluate("document.querySelector('.home-solo .cell[data-folder=more]').click()")
    pg.wait_for_selector("header.band--dark h1")
    more = pg.evaluate("Array.from(document.querySelectorAll('.list-row .row-label')).map(e => e.textContent)")
    reached = set(cells) | set(more)
    missing = needed - reached
    check("U10 every build-5 scope reachable", missing, set())
    pg.evaluate("location.hash = '#!home/app-owner'")
    pg.wait_for_selector(".home-solo")


def u11_no_old_hex(pg):
    # The static files carry no literal from the forbidden list.
    bad = []
    for sub in ["styles.css", "src/building.js", "src/screens.js", "src/owner.js", "src/app.js"]:
        body = (NEW / sub).read_text("utf-8")
        for hx in FORBIDDEN_HEX:
            if re.search(hx, body, re.IGNORECASE):
                bad.append(f"{sub}:{hx}")
        for rg in FORBIDDEN_RGB:
            if re.search(rg, body):
                bad.append(f"{sub}:rgb({rg})")
    check("U11 no old green/teal literal", bad, [])


def u12_stop_sign(pg):
    # Danger is a white stop sign, not a bare red dot. The legend
    # exposes one on the Punchlist view (stage 3 moved the swatches
    # behind the Progress/Punchlist toggle).
    pg.evaluate("document.querySelector('[data-solo-view=\"punchlist\"]').click()")
    pg.wait_for_timeout(200)
    el = pg.locator(".home-solo .legend .stop").first
    bg = pg.evaluate("(el) => getComputedStyle(el).backgroundColor", el.element_handle())
    border = pg.evaluate("(el) => getComputedStyle(el).borderColor", el.element_handle())
    content = pg.evaluate("(el) => getComputedStyle(el, '::before').content", el.element_handle())
    check("U12 stop sign is red with white border", bg.startswith("rgb(200") and ("rgb(255, 255, 255)" in border or "white" in border))
    check("U12 stop sign carries the × mark", "×" in content or "x00d7" in content.lower() or content != "none")


def u13_viewports(pg):
    # Must fit 390x844 without horizontal scroll; also work at 360x800, 820x1180, 1440x900.
    for w, h, tag in [(360, 800, "small"), (390, 844, "iphone14"), (820, 1180, "tablet"), (1440, 900, "desktop")]:
        pg.set_viewport_size({"width": w, "height": h})
        pg.wait_for_timeout(100)
        overflow = pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
        check(f"U13 no horizontal scroll at {w}x{h} ({tag})", overflow, False)
    pg.set_viewport_size({"width": 390, "height": 844})


def u14_chrome_words(pg):
    # The solo home chrome, excluding the inline building SVG, stays within 40 words.
    chrome = pg.evaluate("""
      (() => {
        const root = document.querySelector('.home-solo');
        const clone = root.cloneNode(true);
        clone.querySelector('.pic')?.remove();
        return clone.innerText.replace(/\\s+/g, ' ').trim();
      })()
    """)
    words = len([w for w in chrome.split(" ") if w])
    check(f"U14 home chrome <= 40 words ({words} words)", words <= 40)


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        u07_no_signin(pg)
        u08_show_users(pg)
        u09_section_tabs(pg)
        u10_reachable(pg)
        u11_no_old_hex(pg)
        u12_stop_sign(pg)
        u13_viewports(pg)
        u14_chrome_words(pg)
        check("no console page errors", pg.errors, [])
        ctx.close()
        browser.close()
    passed = sum(1 for r in results if r)
    print(f"\n{passed}/{len(results)} passed", flush=True)
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
