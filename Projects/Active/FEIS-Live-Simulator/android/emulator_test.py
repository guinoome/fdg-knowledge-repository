"""Uses the app on a running emulator the way its owner would.

usage: emulator_test.py CURRENT.apk TESTER.apk OUTDIR
CURRENT is the app as shipped. TESTER packs the same screens as build 0 and takes its updates from this machine,
which offers three of them: one that was tampered with, one that cannot start, and a good one.
"""
import hashlib
import http.server
import json
import pathlib
import re
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
import xml.etree.ElementTree as ET

CURRENT, TESTER, OUT = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
HERE = pathlib.Path(__file__).resolve().parent
WEB = HERE.parent / "web"
RELEASE = json.loads((WEB / "app-bundle.json").read_text("utf-8"))
PKG = "ph.fdg.feis.simulator"
OFFER = "^A newer version is ready"
OUT.mkdir(parents=True, exist_ok=True)


def adb(*args, binary=False, timeout=60):
    p = subprocess.run(["adb", *args], capture_output=True, timeout=timeout)
    return p.stdout if binary else (p.stdout + p.stderr).decode("utf-8", "replace")


def shell(*args):
    return adb("shell", *args)


def nodes():
    for _ in range(6):
        try:
            raw = adb("exec-out", "rm -f /sdcard/w.xml; uiautomator dump /sdcard/w.xml >/dev/null 2>&1; cat /sdcard/w.xml", binary=True, timeout=40).decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            continue
        if "</hierarchy>" not in raw:
            continue
        found = []
        for n in ET.fromstring(raw[raw.index("<"):raw.index("</hierarchy>") + 12]).iter("node"):
            x1, y1, x2, y2 = map(int, re.findall(r"-?\d+", n.get("bounds")))
            label = " ".join(t for t in (n.get("text"), n.get("content-desc")) if t)
            if label and x2 > x1 and y2 > y1:
                found.append((label, (x1 + x2) // 2, (y1 + y2) // 2))
        if any("isn't responding" in n[0] for n in found):
            tap(next(n for n in found if n[0] == "Wait"))
            continue
        return found
    return []


def tap(node):
    shell("input", "tap", str(node[1]), str(node[2]))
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


def gone(pattern, timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        if not find(pattern):
            return
        time.sleep(1)
    raise AssertionError(f"still on screen: {pattern}")


def in_front(pattern, timeout=25):
    end = time.time() + timeout
    while time.time() < end:
        if re.search(rf"(?i)resumedactivity.*({pattern})", shell("dumpsys", "activity", "activities")):
            time.sleep(2)
            return
        time.sleep(1)
    raise AssertionError(f"not in front: {pattern}")


def shot(name):
    (OUT / f"{name}.png").write_bytes(adb("exec-out", "screencap", "-p", binary=True))


def back():
    shell("input", "keyevent", "4")
    time.sleep(1.5)


def launch():
    shell("am", "start", "-W", "-n", f"{PKG}/.MainActivity")


def restart():
    shell("am", "force-stop", PKG)
    launch()


def install(apk):
    adb("uninstall", PKG)
    result = adb("install", str(apk), timeout=180)
    assert "Success" in result, result


def network(on):
    for radio in ("wifi", "data"):
        shell("svc", radio, "enable" if on else "disable")
    time.sleep(4)


def menu(item):
    tap(see("^Menu$"))
    tap(see(f"^{item}$"))


def keyboard():
    return "mInputShown=true" in shell("dumpsys", "input_method")


def to_top():
    """The menu and the verdict are at the top of the page. A finger scrolls there, also when it starts on the building.

    How many movements that takes differs: on a quick phone the next one cuts the glide of the last one short.
    """
    for _ in range(12):
        if find("^Menu$"):
            return
        shell("input", "swipe", "540", "700", "540", "1500", "150")
        time.sleep(1)
    assert find("^Menu$"), "twelve finger movements did not bring the page back to its top"


def web_engine():
    """Main version of the phone's web engine. three.js needs 94 or newer; older ones get the flat drawing."""
    found = re.search(r"Current WebView package[^\n]*?(\d+)\.\d+\.\d+", shell("dumpsys", "webviewupdate"))
    assert found, "no web engine found on this phone"
    return int(found[1])


def ok(text):
    # GitHub shows at most 10 of these per step.
    print(f"::notice title=PASS::{text}", flush=True)


# ---- the update server ------------------------------------------------------

class Updates:
    """Serves one release at a time and remembers which files the phone asked for."""

    def __init__(self):
        self.files, self.asked = {}, []
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                name = self.path.lstrip("/").split("?")[0]
                outer.asked.append(name)
                body = outer.files.get(name)
                self.send_response(200 if body is not None else 404)
                self.send_header("Content-Length", str(len(body or b"")))
                self.end_headers()
                self.wfile.write(body or b"")

            def log_message(self, *args):
                pass

        self.http = http.server.ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()

    def close(self):
        self.http.shutdown()
        self.http.server_close()

    def offer(self, build, version, changes, honest=True):
        files = {f["path"]: (WEB / f["path"]).read_bytes() for f in RELEASE["files"]}
        sums = {path: hashlib.sha256(body).hexdigest() for path, body in files.items()}
        for path, body in changes.items():
            files[path] = body
            if honest:
                sums[path] = hashlib.sha256(body).hexdigest()
            else:
                sums[path] = hashlib.sha256(body + b"!").hexdigest()
        files["app-bundle.json"] = json.dumps({"build": build, "version": version, "notes": "Only for this test.", "files": [{"path": p, "sha256": s} for p, s in sums.items()]}).encode()
        self.files, self.asked[:] = files, []


# ---- what is tested ---------------------------------------------------------

def first_use_without_network():
    install(CURRENT)
    network(False)
    launch()
    see("^Over limit: water speed", 90)
    see(r"^1\.59 m/s")
    see("^Sample data$")
    glued = [n[0] for n in nodes() if re.search(r"[a-z]{3}[A-Z][a-z]", n[0])]
    assert not glued, f"a screen reader says these as one word: {glued}"
    engine = web_engine()
    if engine >= 94:
        see("^(Stop the movement|Let the water move)$", 90)  # this button is only there with the 3D building
    else:
        see("flat drawing, because the 3D one could not start here", 90)
    time.sleep(3)
    shot("01-first-screen")
    ok(f"With no network at all the app opens on the sample: 1.59 m/s, over the limit, with {'the 3D building' if engine >= 94 else 'the flat drawing and the reason for it'} (web engine {engine})")
    tap(see("^Try DN50$"))
    see("^1 check missing: suction")
    see(r"^1\.20 m/s")
    time.sleep(1)
    shot("02-dn50")
    restart()
    see("^1 check missing: suction", 60)
    tap(see("^Type it$"))
    time.sleep(2)
    shot("07-typing")
    assert keyboard(), "the keyboard did not open"
    assert not find("^Pump speed$"), "the controls cover the field that is being typed in"
    shell("input", "text", "2.5")
    shell("input", "keyevent", "66")
    see("^Pump speed$")
    assert not keyboard(), "the keyboard stays open after Done"
    to_top()
    see("^Within your limits")
    ok("DN50 gives 1.20 m/s, the work is still there after a restart, and typing the maker's NPSH turns the last check green")
    tap(see("^Top tap$"))
    see("^Over limit: tap pressure")
    time.sleep(2)
    shot("08-top-tap")
    tap(see("^Chilled water$"))
    see("^Over limit: cooling flow")
    time.sleep(2)
    shot("09-chilled-water")
    tap(see("^Roof tank$"))
    see("^Within your limits")
    ok("Top tap and Chilled water open with their own numbers, and Roof tank keeps its own")


def report_print_and_share():
    menu("Report")
    see("^Water study: roof tank")
    time.sleep(1)
    shot("10-report")
    tap(see("^Print or PDF$"))
    in_front("printspooler")
    time.sleep(8)
    shot("03-print")
    back()
    in_front(re.escape(PKG))
    tap(see("^Share as text$"))
    in_front("chooser|resolver")
    shot("11-share")
    back()
    in_front(re.escape(PKG))
    see("^Water study: roof tank")
    back()
    gone("^Water study: roof tank")
    see("^Within your limits")
    ok("The report opens the phone's own print screen and share sheet, and the back button closes only the report")


def large_text_and_sideways():
    shell("settings", "put", "system", "font_scale", "2.0")
    time.sleep(4)
    see("^Within your limits")
    shot("04-text-200")
    shell("settings", "put", "system", "font_scale", "1.0")
    time.sleep(3)
    shell("settings", "put", "system", "accelerometer_rotation", "0")
    shell("settings", "put", "system", "user_rotation", "1")
    time.sleep(5)
    see("^Within your limits")
    see("^Pump speed")
    shot("05-sideways")
    shell("settings", "put", "system", "user_rotation", "0")
    time.sleep(4)
    see("^Within your limits")
    ok("Text at 200% and the phone on its side both work, and the screen comes back to normal")


def the_phone_stops_the_drawing():
    adb("root")
    time.sleep(3)
    adb("wait-for-device")
    before = shell("pidof", PKG).strip()
    victims = [line.split()[0] for line in shell("ps", "-A", "-o", "PID,NAME").splitlines() if "sandboxed_process" in line]
    assert victims and before, f"no page process found: {victims} {before}"
    shell("kill", "-9", *victims)
    see("3D drawing stopped", 60)
    see("^Within your limits")
    assert shell("pidof", PKG).strip() == before, "the app itself was closed"
    shot("06-flat-after-stop")
    ok("When the phone kills the page to save memory, the app comes back by itself with the flat drawing and the same numbers")
    back()
    time.sleep(2)
    assert not re.search(rf"(?i)resumedactivity.*{re.escape(PKG)}", shell("dumpsys", "activity", "activities")), "back did not leave the app"


def ready_for_the_next_part():
    """After a part that failed: the app fresh on the screen with DN50 and the maker's NPSH, as the next part expects it."""
    shell("settings", "put", "system", "font_scale", "1.0")
    shell("settings", "put", "system", "user_rotation", "0")
    network(True)
    install(CURRENT)
    launch()
    tap(see("^Try DN50$", 90))
    tap(see("^Type it$"))
    time.sleep(2)
    shell("input", "text", "2.5")
    shell("input", "keyevent", "66")
    time.sleep(2)
    to_top()


def updates():
    server = Updates()
    try:
        three_updates(server)
    finally:
        server.close()


def three_updates(server):
    marker = b"<h1>FEIS Live Simulator</h1>"  # at the top: what is below the screen cannot be seen
    page = (WEB / "index.html").read_bytes()
    assert page.count(marker) == 1
    install(TESTER)
    network(True)
    server.offer(5, "tampered", {"src/ui/app.js": b"document.title = 'tampered'"}, honest=False)
    launch()
    see("^Over limit: water speed", 90)
    for _ in range(60):
        if "src/ui/app.js" in server.asked:
            break
        time.sleep(1)
    assert "src/ui/app.js" in server.asked, f"the app never fetched the changed file: {server.asked}"
    time.sleep(5)
    assert not find(OFFER), "a tampered update must never be offered"
    ok("An update whose file does not match its checksum is never offered")

    tap(see("^Try DN50$"))
    see("^1 check missing: suction")
    server.offer(6, "broken", {"src/ui/app.js": b"throw new Error('cannot start')"})
    menu("Look for an update")
    see(OFFER)
    see("broken")
    tap(see("(?i)^update now$"))
    gone(OFFER)
    see("^1 check missing: suction", 90)
    ok("An update that cannot start is taken back by itself: the old version returns with the same numbers")

    server.offer(7, "good", {"index.html": page.replace(marker, b"<h1>NEW SCREENS</h1>")})
    menu("Look for an update")
    see(OFFER)
    shot("12-update")
    tap(see("(?i)^later$"))
    gone(OFFER)
    menu("Look for an update")
    tap(see("(?i)^update now$"))
    gone(OFFER)
    see("NEW SCREENS", 60)
    see("^1 check missing: suction")
    fetched = sorted(set(server.asked) - {"app-bundle.json"})
    assert fetched == ["index.html"], f"files that did not change were downloaded again: {fetched}"
    network(False)
    restart()
    see("NEW SCREENS", 60)
    see("^1 check missing: suction")
    network(True)
    ok("A good update arrives without a reinstall, downloads only the changed file, keeps the work, and is still there offline")


def live_source():
    """The addresses inside the shipped app really serve this build."""
    sources = re.findall(r"<item>(https://[^<]*)</item>", (HERE / "res/values/values.xml").read_text("utf-8"))
    why = ""
    for _ in range(28):  # GitHub can serve the old file for 5 minutes after a push
        for source in sources:
            try:
                get = lambda path: urllib.request.urlopen(source + path, timeout=30).read()
                if json.loads(get("app-bundle.json")) != RELEASE:
                    why = f"another build at {source}"
                    continue
                wrong = [f["path"] for f in RELEASE["files"] if hashlib.sha256(get(f["path"])).hexdigest() != f["sha256"]]
                if not wrong:
                    ok("GitHub serves exactly this build at an address the shipped app looks at")
                    return
                why = f"different files at {source}: {wrong}"
            except OSError as e:
                why = why or f"{source}: {e}"
        time.sleep(15)
    raise AssertionError(f"no address in the app serves this build: {why}")


def old_phone():
    """Android 9 as it left the factory has a web engine from 2018, which cannot run the page."""
    install(CURRENT)
    launch()
    found = see("(?i)update your browser|^Over limit: water speed", 90)
    time.sleep(2)
    shot("01-old-phone")
    if "update your browser" in found[0].lower():
        ok("A phone with an outdated web engine gets a clear message on what to update, not an empty screen")
    else:
        ok("The app also runs on this older Android")


def fail(text):
    print("::error title=FAIL::" + text.replace("%", "%25").replace("\r", "").replace("\n", "%0A")[:3500], flush=True)


def explain(part, e, times):
    """The message goes out first: on a phone that hardly answers, everything after it may fail too."""
    way = " > ".join(f"{f.name}:{f.lineno}" for f in traceback.extract_tb(e.__traceback__))
    fail(f"{part}: {type(e).__name__}: {e}\nat {way}")
    looks = [("picture", lambda: shot(f"00-failure-{times}"))]
    if times == 1:  # GitHub shows ten messages at most
        looks += [
            ("app log", lambda: adb("logcat", "-d", "-t", "60", "-s", "FEISSIM", "chromium", timeout=30)),
            ("busiest", lambda: adb("shell", "top", "-b", "-n", "1", "-m", "8", "-o", "PID,%CPU,%MEM,TIME+,ARGS", timeout=30)),
            ("crash log", lambda: adb("logcat", "-b", "crash", "-d", timeout=30)[-1500:]),
            ("emulator", why_the_emulator_stopped),
            ("whole log", lambda: print(adb("logcat", "-d", "-t", "300", timeout=30))),
        ]
    for name, look in looks:
        try:
            said = look()
        except Exception as x:
            said = f"no answer ({type(x).__name__})"
        if said:
            fail(f"{name}: {said}")


def nothing_crashed():
    assert adb("get-state").strip() == "device", "the phone does not answer, so nobody can say that nothing crashed"
    crashes = adb("logcat", "-b", "crash", "-d")
    assert PKG not in crashes, crashes[-3000:]
    hangs = [line for line in adb("logcat", "-d", "-b", "main,system").splitlines() if f"ANR in {PKG}" in line]
    assert not hangs, hangs


# ---- the emulator itself ----------------------------------------------------

def emulator_runs():
    return subprocess.run(["pgrep", "qemu"], capture_output=True).returncode == 0


def why_the_emulator_stopped():
    look = "pgrep -l qemu || echo the emulator program has stopped; sudo -n dmesg | grep -iE 'qemu|out of memory' | tail -4; free -m | head -2; tail -c 900 \"$1\""
    return subprocess.run(["sh", "-c", look, "sh", str(OUT.parent / "emulator.log")], capture_output=True, text=True, timeout=20).stdout


def prepare():
    adb("logcat", "-G", "8M")
    adb("logcat", "-c")
    shell("settings", "put", "global", "hide_error_dialogs", "1")  # a hanging home screen must not cover the app; the app's own hangs are looked up after each part


def start_the_emulator_again():
    subprocess.run(["sh", str(HERE / "start_emulator.sh"), str(OUT.parent / "emulator.log")], check=True, timeout=600)
    prepare()


def go(parts):
    """Each part is tried, also after one has failed: one run then shows everything there is to repair.

    A part is done a second time only when the emulator program itself has stopped, because then nothing can be seen
    of the app any more. What the app gets wrong is never tried twice.
    """
    failed = []
    for part in parts:
        for chance in (1, 2):
            try:
                if chance == 2:
                    start_the_emulator_again()
                if (failed or chance == 2) and part in (report_print_and_share, large_text_and_sideways, the_phone_stops_the_drawing):
                    ready_for_the_next_part()
                part()
                nothing_crashed()
                break
            except Exception as e:
                if chance == 1 and not emulator_runs():
                    print(f"::warning title=EMULATOR::The emulator program stopped during {part.__name__}. It is started again and this part is repeated.%0A" + why_the_emulator_stopped().replace("%", "%25").replace("\n", "%0A"), flush=True)
                    continue
                failed.append(part.__name__)
                explain(part.__name__, e, len(failed))
                break
    return failed


def main():
    version = int(shell("getprop", "ro.build.version.sdk"))
    prepare()
    failed = go([old_phone] if version < 30 else [first_use_without_network, report_print_and_share, large_text_and_sideways, the_phone_stops_the_drawing, updates, live_source])
    assert not failed, f"failed: {', '.join(failed)}"
    ok("No crash and no hang in the whole run")


if __name__ == "__main__":
    main()
