"""Installs the APK on the running emulator and uses the app as a learner would."""
import json, os, re, subprocess, sys, time
import xml.etree.ElementTree as ET

APK, OUT, API, OFFLINE = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4] == "1"
PKG = "ph.fdg.feis.mpreviewer"
os.makedirs(OUT, exist_ok=True)
steps, shots = [], 0


def adb(*args, binary=False, timeout=180):
    p = subprocess.run(["adb", *args], capture_output=True, timeout=timeout)
    return p.stdout if binary else (p.stdout + p.stderr).decode("utf-8", "replace")


def nodes():
    """Everything on screen; a ticking timer can make one dump fail, so try again."""
    for _ in range(8):
        raw = adb("exec-out", "rm -f /sdcard/w.xml; uiautomator dump /sdcard/w.xml >/dev/null 2>&1; cat /sdcard/w.xml", binary=True).decode("utf-8", "replace")
        if "</hierarchy>" not in raw:
            continue
        found = []
        for n in ET.fromstring(raw[raw.index("<"):raw.index("</hierarchy>") + 12]).iter("node"):
            x1, y1, x2, y2 = map(int, re.findall(r"-?\d+", n.get("bounds")))
            found.append(dict(text=n.get("text") or "", desc=n.get("content-desc") or "", on=n.get("enabled") == "true", box=(x1, y1, x2, y2)))
        anr = [n for n in found if n["text"] in ("Wait", "Close app") and any("responding" in m["text"] for m in found)]
        if anr:
            tap([n for n in anr if n["text"] == "Wait"][0])
            continue
        return found
    return []


def tap(n):
    x1, y1, x2, y2 = n["box"]
    adb("shell", "input", "tap", str((x1 + x2) // 2), str((y1 + y2) // 2))


def match(n, pattern):
    return re.search(pattern, n["text"]) or re.search(pattern, n["desc"])


def see(pattern, timeout=60, scroll=False, after=None):
    end, swipes = time.time() + timeout, 0
    while time.time() < end:
        ns = nodes()
        start = next((n["box"][3] for n in ns if after and match(n, after)), None if after else 0)
        if start is not None:
            for n in ns:
                x1, y1, x2, y2 = n["box"]
                if match(n, pattern) and n["on"] and x2 > x1 and y2 - y1 > 8 and y1 >= start and (not scroll or (y1 + y2) // 2 < H * 0.93):
                    return n
        if scroll:
            up = swipes % 16 < 10  # look down the page first, then back up
            a, b = (0.7, 0.4) if up else (0.4, 0.7)
            adb("shell", "input", "swipe", str(W // 2), str(int(H * a)), str(W // 2), str(int(H * b)), "300")
            swipes += 1
        time.sleep(0.7)
    raise AssertionError(f"not on screen: {pattern}; saw {[n['text'] or n['desc'] for n in ns if n['text'] or n['desc']][:25]}")


def shot(name):
    global shots
    shots += 1
    with open(f"{OUT}/{shots:02d}-{name}.png", "wb") as f:
        f.write(adb("exec-out", "screencap", "-p", binary=True))


def step(name):
    steps.append(name)
    print("OK", name, flush=True)


def launch():
    out = adb("shell", "am", "start", "-W", "-n", f"{PKG}/.MainActivity")
    assert "Error" not in out, out


def finish(error=None):
    crash = adb("logcat", "-d", "-b", "crash")
    if PKG in crash:
        error = (error or "") + " app crash: " + crash[-1500:]
    json.dump(dict(api=API, android=ANDROID, offline=OFFLINE, passed=steps, error=error), open(f"{OUT}/result.json", "w"), indent=1)
    if error:
        shot("failure")
        open(f"{OUT}/logcat.txt", "w").write(adb("logcat", "-d", "-t", "400"))
        print(f"::error title=Android {ANDROID} (API {API})::{error[:900]}".replace("\n", " "))
        sys.exit(1)
    print(f"::notice title=Android {ANDROID} (API {API})::{len(steps)} steps passed: {'; '.join(steps)}")


W, H = map(int, re.findall(r"(\d+)x(\d+)", adb("shell", "wm", "size"))[-1])
ANDROID = adb("shell", "getprop", "ro.build.version.release").strip()
try:
    if OFFLINE:
        adb("shell", "svc wifi disable; svc data disable")
    out = adb("install", APK)
    assert "Success" in out, out
    step("installs")
    launch()
    see(r"^41 practice questions .* pack v1 \(preview\)")
    shot("home")
    step("first start loads 41 questions" + (" with no network" if OFFLINE else ""))
    see(r"[Nn]ot affiliated", scroll=True)
    step("shows the independence disclaimer")

    tap(see(r"^Study by topic$", scroll=True))
    tap(see(r"^Start \d+ question", scroll=True))
    see(r"^Question 1 of")
    tap(see(r"^Option A\.", scroll=True))
    tap(see(r"^Check answer$", scroll=True))
    see(r"^Explanation$", scroll=True)
    shot("study-explanation")
    step("study: answer checked with explanation")

    adb("shell", "am", "force-stop", PKG)
    launch()
    see(r"^Continue where you left off$")
    tap(see(r"^Resume$", scroll=True, after=r"^Practice \W question"))
    see(r"^Question 1 of")
    step("study session survives a force-stop")
    tap(see(r"^Back$"))

    tap(see(r"^Mock and random exams$", scroll=True))
    tap(see(r"^Start random exam$", scroll=True))
    see(r"^All questions$", timeout=90)
    tap(see(r"^Option A\.", scroll=True, timeout=90))
    shot("exam")
    step("timed exam starts")
    adb("shell", "am", "force-stop", PKG)
    launch()
    tap(see(r"^Resume$", scroll=True, timeout=90, after=r"^Exam \W question"))
    see(r"^1 of \d+ answered", timeout=90)
    step("exam and its answer survive a force-stop")
    tap(see(r"^All questions$", timeout=90))
    tap(see(r"^Submit exam$", timeout=90))
    see(r"^Submit your exam\?$", timeout=90)
    tap(see(r"^Submit$", timeout=90))
    see(r"practice pass mark", scroll=True)
    shot("results")
    see(r"^By topic$", scroll=True)
    step("submitting shows results by topic")

    out = adb("install", "-r", APK)
    assert "Success" in out, out
    launch()
    tap(see(r"^History and progress$", scroll=True))
    see(r"pass mark", scroll=True)
    assert not any("No exams finished yet" in n["text"] for n in nodes()), "history was lost"
    shot("history")
    step("installing over the app keeps the history")
    finish()
except Exception as e:
    finish(f"{type(e).__name__}: {e}")
