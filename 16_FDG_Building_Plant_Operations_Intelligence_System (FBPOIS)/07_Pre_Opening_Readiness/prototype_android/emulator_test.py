"""Uses the app on a running emulator the way its owner would.

usage: emulator_test.py OLD.apk TAMPERED.apk CURRENT.apk OUTDIR
OLD packs build 0 and updates from the live GitHub source. TAMPERED packs build 0 and is offered an update whose
files do not match their checksums, served from this machine. CURRENT is the app as shipped.
"""
import functools
import http.server
import json
import pathlib
import re
import subprocess
import sys
import threading
import time
import urllib.request
import xml.etree.ElementTree as ET

OLD, TAMPERED, CURRENT, OUT = (pathlib.Path(a).resolve() for a in sys.argv[1:5])
HERE = pathlib.Path(__file__).resolve().parent
WEB = HERE.parent / "prototype_pre-opening"
RELEASE = json.loads((WEB / "app-bundle.json").read_text("utf-8"))
PKG = "ph.fdg.fbpois.preopen"
# Exact, because the faded "Comment saved" message stays readable to uiautomator.
COMMENT_BUTTON = r"^Comment( ?\d+)?$"
OUT.mkdir(parents=True, exist_ok=True)


def adb(*args, binary=False):
    p = subprocess.run(["adb", *args], capture_output=True, timeout=180)
    return p.stdout if binary else (p.stdout + p.stderr).decode("utf-8", "replace")


def nodes():
    for _ in range(6):
        raw = adb("exec-out", "rm -f /sdcard/w.xml; uiautomator dump /sdcard/w.xml >/dev/null 2>&1; cat /sdcard/w.xml", binary=True).decode("utf-8", "replace")
        if "</hierarchy>" not in raw:
            continue
        found = []
        for n in ET.fromstring(raw[raw.index("<"):raw.index("</hierarchy>") + 12]).iter("node"):
            x1, y1, x2, y2 = map(int, re.findall(r"-?\d+", n.get("bounds")))
            field = "[field]" if "EditText" in (n.get("class") or "") else ""
            label = " ".join(t for t in (field, n.get("text"), n.get("content-desc")) if t)
            if label and x2 > x1 and y2 > y1:
                found.append((label, (x1 + x2) // 2, (y1 + y2) // 2, (x1, y1, x2 - x1)))
        if any("isn't responding" in n[0] for n in found):
            tap(next(n for n in found if n[0] == "Wait"))
            continue
        return found
    return []


def tap(node):
    adb("shell", "input", "tap", str(node[1]), str(node[2]))
    time.sleep(1.2)


def find(pattern):
    return next((n for n in nodes() if re.search(pattern, n[0])), None)


def see(pattern, timeout=60):
    end = time.time() + timeout
    while time.time() < end:
        n = find(pattern)
        if n:
            return n
        time.sleep(1)
    raise AssertionError(f"not on screen: {pattern}\nsaw: {[n[0][:60] for n in nodes()][:40]}")


def reach(pattern):
    """Scrolls down until it is on screen, clear of the buttons that float at the bottom."""
    width, height = map(int, re.findall(r"(\d+)x(\d+)", adb("shell", "wm", "size"))[-1])
    for _ in range(12):
        n = find(pattern)
        if n and n[2] < height * 0.75:
            return n
        adb("shell", "input", "swipe", str(width // 2), str(int(height * 0.6)), str(width // 2), str(int(height * 0.35)), "400")
        time.sleep(1)
    raise AssertionError(f"not reached by scrolling: {pattern}")


def gone(pattern, timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        if not find(pattern):
            return
        time.sleep(1)
    raise AssertionError(f"still on screen: {pattern}")


def see_phone_sheet():
    for _ in range(20):
        if re.search(r"(?i)resumedactivity.*(chooser|resolver)", adb("shell", "dumpsys", "activity", "activities")):
            time.sleep(2)
            return
        time.sleep(1)
    raise AssertionError("the phone's own picker did not open")


def shot(name):
    (OUT / f"{name}.png").write_bytes(adb("exec-out", "screencap", "-p", binary=True))


def back():
    adb("shell", "input", "keyevent", "4")
    time.sleep(1.2)


def launch():
    adb("shell", "am", "start", "-W", "-n", f"{PKG}/.MainActivity")


def restart():
    adb("shell", "am", "force-stop", PKG)
    launch()


def install(apk):
    adb("uninstall", PKG)
    result = adb("install", str(apk))
    assert "Success" in result, result


def network(on):
    for radio in ("wifi", "data"):
        adb("shell", "svc", radio, "enable" if on else "disable")
    time.sleep(4)


def ok(text):
    # GitHub shows at most 10 of these per step.
    print(f"::notice title=PASS::{text}", flush=True)


def wait_until_published():
    sources = re.findall(r"<item>(https://[^<]*)</item>", (HERE / "res/values/values.xml").read_text("utf-8"))
    for _ in range(40):
        for source in sources:
            try:
                with urllib.request.urlopen(f"{source}app-bundle.json?t={time.time()}") as r:
                    if json.load(r) == RELEASE:
                        return
            except OSError:
                pass
        time.sleep(15)
    raise AssertionError("GitHub is not serving this build yet")


def serve_tampered():
    folder = OUT / "tampered"
    for f in RELEASE["files"]:
        target = folder / f["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((WEB / f["path"]).read_bytes())
    (folder / "src/app.js").write_text("document.title='tampered'", "utf-8")
    (folder / "app-bundle.json").write_text(json.dumps(dict(RELEASE, version="tampered")), "utf-8")
    asked_for = []

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            asked_for.append(self.path)

    handler = functools.partial(Handler, directory=str(folder))
    threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 8000), handler).serve_forever, daemon=True).start()
    return asked_for


def updating_from_an_old_version():
    install(OLD)
    launch()
    # The pop-up waits until every file is in, and GitHub can serve old ones for 5 minutes after a push.
    see("^Update available", 480)
    see(re.escape(RELEASE["version"]))
    shot("1-update-popup")
    ok("An old install shows the 'Update available' pop-up, offered by the live GitHub source")
    tap(see("(?i)^later$"))
    gone("^Update available")
    tap(see("^Cora"))
    see("(?i)to verify")
    tap(see(COMMENT_BUTTON))
    tap(see(r"\[field\]"))
    adb("shell", "input", "text", "Bigger%sroom%snumbers")
    time.sleep(1)
    tap(see("^Save comment"))
    see("^Comment ?1$")
    ok("'Later' closes the pop-up, sign-in works, and a comment can be saved")
    tap(see(COMMENT_BUTTON))
    see("test-0")
    tap(see("^Check for update"))
    tap(see("(?i)^update now$"))
    gone("^Update available")
    time.sleep(8)
    see("^Comment ?1$", 60)
    tap(see(COMMENT_BUTTON))
    see(re.escape(f"Version {RELEASE['version']} (build {RELEASE['build']})"))
    see("Bigger room numbers")
    shot("2-after-update")
    ok("'Update now' switched to the new version without a reinstall and kept the sign-in and the comment")
    back()
    gone(r"\[field\]")
    see("(?i)to verify")
    network(False)
    restart()
    see("(?i)to verify")
    tap(see("^Comment ?1$"))
    see(re.escape(f"Version {RELEASE['version']} (build {RELEASE['build']})"))
    network(True)
    ok("The back button closes only the comment panel. Restarted with no network: still the new version, comment still there")


def using_the_phone():
    install(CURRENT)
    launch()
    tap(see("^Cora", 90))
    see("(?i)to verify")
    time.sleep(12)
    assert not find("^Update available"), "the current version must not offer itself an update"
    shot("3-home")
    ok("The shipped APK opens on its own screens and does not offer an update it already has")
    # The building is one picture to Android, so the roof deck "+" is found by its place in the drawing.
    x, y, width = see("progress picture")[3]
    tap(("+", round(x + 0.7355 * width), round(y + 0.0975 * width)))
    see("Name of plant item")
    tap(see("(?i)^cancel$"))
    see("(?i)to verify")
    tap(see("Report"))
    tap(see("(?i)choose file|no file chosen|tap to take"))
    see_phone_sheet()
    shot("4-photo-picker")
    back()
    see("(?i)tap to take")
    ok("The + tile asks for a name in a phone dialog, and the photo field opens the phone's own picker")
    back()
    see("(?i)to verify")
    tap(see(COMMENT_BUTTON))
    tap(see(r"\[field\]"))
    adb("shell", "input", "text", "Hello")
    time.sleep(1)
    tap(see("^Save comment"))
    tap(see("^Comment ?1$"))
    tap(see("^Send all comments"))
    see_phone_sheet()
    shot("5-share")
    ok("'Send all comments' opens the phone's share sheet")
    back()
    back()
    gone(r"\[field\]")


def being_the_app_owner():
    tap(see("^Sign out$"))
    tap(see("^Owner"))
    see("^Plant$")
    shot("6-owner-home")
    tap(reach("^Hotel$"))
    see("Floors that open first")
    shot("7-owner-hotel")
    tap(see(r"\b20\d\d\b"))
    see("(?i)^set$")
    tap(see("(?i)^cancel$"))
    back()
    tap(reach("^View as$"))
    tap(see("^Chief Engineer$"))
    see("^Viewing as Ana")
    shot("8-viewing-as")
    tap(see("^Exit$"))
    see("^Plant$")
    gone("^Viewing as")
    ok("The App Owner signs in, gets the phone's date picker for the last days, views as the Chief Engineer and comes back")


def refusing_a_tampered_update():
    asked_for = serve_tampered()
    install(TAMPERED)
    launch()
    see("^Cora", 90)
    for _ in range(90):
        if "/src/app.js" in asked_for:
            break
        time.sleep(1)
    assert "/src/app.js" in asked_for, f"the app never fetched the changed file: {asked_for}"
    time.sleep(5)
    assert not find("^Update available"), "a tampered update must never be offered"
    tap(see(COMMENT_BUTTON))
    see("test-0")
    ok("An update whose files do not match their checksums is never offered, and the old version keeps working")


def main():
    wait_until_published()
    adb("logcat", "-c")
    try:
        updating_from_an_old_version()
        using_the_phone()
        being_the_app_owner()
        refusing_a_tampered_update()
        crashes = adb("logcat", "-b", "crash", "-d")
        assert PKG not in crashes, crashes[-3000:]
        ok("No crash in the whole run")
    except Exception as e:
        shot("failure")
        app_log = adb("logcat", "-d", "-t", "20", "-s", "FBPOIS")
        print("::error title=FAIL::" + f"{type(e).__name__}: {e}\napp log: {app_log}".replace("%", "%25").replace("\n", "%0A")[:3500], flush=True)
        print(adb("logcat", "-d", "-t", "300"))
        raise


main()
