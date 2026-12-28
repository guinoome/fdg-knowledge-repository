"""Uses the app on the running emulator as its owner would.

usage: emulator_smoke.py NEW.apk OUTDIR API OLD.apk
Makes history in the published version 0.3.0 (it opens on a dashboard), installs the new one over
it, then cuts the network, studies, takes an exam with instant checking, and looks at the history.

usage: emulator_smoke.py NEW.apk OUTDIR API board
On a clean install without a network: one subject of the board exam simulation, with the clock
running on while the app is closed.

usage: emulator_smoke.py NEW.apk OUTDIR API live
On a clean install without a network: drags a live diagram, lets the clock run out in one live
exam, answers another by hand without a clock, and shows that it is kept.

usage: emulator_smoke.py NEW.apk OUTDIR API sync
For a build whose content address has a newer pack than the build contains: downloads it, then
restarts without a network and shows that the new questions are still there.
"""
import json, os, re, subprocess, sys, time, zipfile
import xml.etree.ElementTree as ET

APK, OUT, API, OLD = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
PACK = json.loads(zipfile.ZipFile(APK).read("assets/content/manifest.json"))
PKG = "ph.fdg.feis.mpreviewer"
os.makedirs(OUT, exist_ok=True)
steps, shots, touches = [], 0, []


def adb(*args, binary=False, timeout=180):
    p = subprocess.run(["adb", *args], capture_output=True, timeout=timeout)
    return p.stdout if binary else (p.stdout + p.stderr).decode("utf-8", "replace")


def touched(what):
    touches.append(time.strftime("%H:%M:%S ") + what)


def nodes():
    """Everything on screen; a ticking timer can make one dump fail, so try again."""
    for _ in range(8):
        raw = adb("exec-out", "rm -f /sdcard/w.xml; uiautomator dump /sdcard/w.xml >/dev/null 2>&1; cat /sdcard/w.xml", binary=True).decode("utf-8", "replace")
        if "</hierarchy>" not in raw:
            continue
        found = []
        for n in ET.fromstring(raw[raw.index("<"):raw.index("</hierarchy>") + 12]).iter("node"):
            x1, y1, x2, y2 = map(int, re.findall(r"-?\d+", n.get("bounds")))
            found.append(dict(text=n.get("text") or "", desc=n.get("content-desc") or "", on=n.get("enabled") == "true", box=(x1, y1, x2, y2), edit="EditText" in (n.get("class") or "")))
        anr = [n for n in found if n["text"] in ("Wait", "Close app") and any("responding" in m["text"] for m in found)]
        if anr:
            touched("dialog: " + " / ".join(n["text"] for n in found if n["text"])[:120])
            tap([n for n in anr if n["text"] == "Wait"][0])
            continue
        return found
    return []


def tap(n):
    x1, y1, x2, y2 = n["box"]
    touched(f"tap {(n['text'] or n['desc'])[:50]}")
    adb("shell", "input", "tap", str((x1 + x2) // 2), str((y1 + y2) // 2))


def match(n, pattern):
    return re.search(pattern, n["text"]) or re.search(pattern, n["desc"])


def drag(a, b):
    """One finger from height a to height b. `input swipe` stops the clock while a busy app takes in
    the touch, and may then let go without having moved: that is a tap on whatever is under it. A
    real finger always moves, so newer Androids get every movement by itself."""
    touched("scroll")
    x, ys = W // 2, [int(H * (a + (b - a) * i / 8)) for i in range(9)]
    if API >= 30:
        adb("shell", "; ".join(f"input motionevent {'DOWN' if i == 0 else 'MOVE'} {x} {y}" for i, y in enumerate(ys)) + f"; input motionevent UP {x} {ys[-1]}")
    else:
        adb("shell", "input", "swipe", str(x), str(ys[0]), str(x), str(ys[-1]), "800")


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
            drag(*((0.7, 0.4) if up else (0.4, 0.7)))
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
    crash, log = adb("logcat", "-d", "-b", "crash"), adb("logcat", "-d")
    if PKG in crash:
        error = (error or "") + " app crash: " + crash[-1500:]
    if f"ANR in {PKG}" in log:  # nodes() taps "Wait" when any app hangs; ours may not hang unnoticed
        error = (error or "") + " the app stopped responding"
    json.dump(dict(api=API, android=ANDROID, network=net, passed=steps, error=error, touches=touches), open(f"{OUT}/result.json", "w"), indent=1)
    if error:
        shot("failure")
        open(f"{OUT}/logcat.txt", "w").write("\n".join(l for l in log.splitlines() if re.search(rf"{PKG}|Choreographer|ANR in|ActivityTaskManager|WindowManager", l))[-400_000:])
        print(f"::error title=Android {ANDROID} (API {API})::{error[:900]} last touches: {touches[-6:]}".replace("\n", " "))
        sys.exit(1)
    print(f"::notice title=Android {ANDROID} (API {API})::{len(steps)} steps passed: {'; '.join(steps)}")


def network():
    """The phone's own view of its default network, and whether the emulator's gateway answers."""
    m = re.search(r"Active default network: (\S+)", adb("shell", "dumpsys", "connectivity"))
    return m.group(1) if m else "unknown", " 0% packet loss" in adb("shell", "ping", "-c", "1", "-W", "3", "10.0.2.2")


def go_offline():
    end = time.time() + 90  # a phone that has just started may still be connecting
    while time.time() < end and network()[0] in ("none", "unknown"):
        time.sleep(3)
    net["before"] = network()
    assert net["before"][0] not in ("none", "unknown"), f"no network to switch off: {net}"

    def is_off(seconds):
        """Off, and still off some seconds later: between Wi-Fi and mobile data there is a short gap."""
        end, quiet = time.time() + seconds, 0
        while time.time() < end:
            quiet = quiet + 1 if network() == ("none", False) else 0
            if quiet == 4:
                return True
            time.sleep(2)
        return False

    off = "svc wifi disable; svc data disable"
    adb("shell", "cmd connectivity airplane-mode enable; " + off)
    # Android 10 and older have no such command, and there Wi-Fi alone comes back after a minute.
    # The emulator allows root, which can set airplane mode directly.
    if int(API) < 30 or not is_off(35):
        net["root"] = adb("root").strip()
        time.sleep(3)
        adb("wait-for-device")
        net["said"] = adb("shell", "settings put global airplane_mode_on 1; am broadcast -a android.intent.action.AIRPLANE_MODE --ez state true; " + off)[-300:]
        if not is_off(60):
            net["links"] = adb("shell", "ip -o addr")[-900:]
    still_offline()


def still_offline():
    net["after"] = network()
    assert net["after"] == ("none", False), f"the network is still on: {net}"


def home():
    """The first screen."""
    launch()
    return see(rf"^{PACK['question_count']} practice questions .* pack v{PACK['pack_version']} \(preview\)", timeout=90)


def old_home():
    """The same screen in version 0.3.0, behind its dashboard."""
    launch()
    see(r"^HVAC & MEP Library$", timeout=90)
    tap(see(r"^Master Plumber Reviewer$", scroll=True))
    see(r"^\d+ practice questions", timeout=90)


def databases():
    """The app's database files, where the emulator allows root."""
    adb("root")
    time.sleep(3)
    adb("wait-for-device")
    return {w for w in adb("shell", f"ls /data/data/{PKG}/databases").split() if w.endswith(".db")}


def library_file():
    """A fingerprint of the project file that versions 0.2.0 and 0.3.0 kept for their library."""
    return adb("shell", f"cd /data/data/{PKG}/databases && md5sum library.db library.db-wal 2>/dev/null").split()


def type_into_the_box(text):
    tap(next(n for n in nodes() if n["edit"]))
    time.sleep(1)
    adb("shell", "input", "text", text)
    if "mInputShown=true" in adb("shell", "dumpsys", "input_method"):
        adb("shell", "input", "keyevent", "4")
        time.sleep(1)


def old_project():
    """Starts a project in the library that version 0.3.0 still has."""
    launch()
    tap(see(r"^HVAC & MEP Library$", timeout=90))
    tap(see(r"^Templates$"))
    tap(see(r"^20\. RFI Register and Forms$", scroll=True, timeout=120))
    tap(see(r"^RFI register$", scroll=True, timeout=120))
    tap(see(r"^New project$"))
    see(r"^Create$")
    type_into_the_box("Clinic")
    tap(see(r"^Create$"))
    see(r"^Add RFI$", scroll=True)
    adb("shell", "am", "force-stop", PKG)


def clock():
    """Seconds left on the exam's clock."""
    n = see(r"^Time left")
    total = 0
    for part in re.search(r"\d+(:\d+)+", n["desc"] or n["text"]).group().split(":"):
        total = total * 60 + int(part)
    return total


def board():
    out = adb("install", APK)
    assert "Success" in out, out
    go_offline()
    home()
    shot("home")
    see(r"^Practice problems$", scroll=True)
    shot("home-practice")
    tap(see(r"^Board exam simulation$", scroll=True))
    see(r"^Board hours$")
    shot("board")
    first = see(r"^\d+ questions . 2 hours . weight 10%$", scroll=True, timeout=120)
    quick = 2 * int(re.match(r"\d+", first["text"]).group())
    shorter = " ".join(f"{n} {unit}{'' if n == 1 else 's'}" for n, unit in ((quick // 60, "hour"), (quick % 60, "minute")) if n)
    tap(see(r"^2 min each$", scroll=True))
    see(rf"^\d+ questions . {shorter} . weight 10%$", scroll=True)
    shot("board-quick")
    tap(see(r"^Board hours$", scroll=True))
    see(r"^\d+ questions . 2 hours . weight 10%$", scroll=True)
    step(f"a finger switches Plumbing Arithmetic between 2 hours and {shorter}")
    for subject, time_and_weight in (
        ("Plumbing Arithmetic", "2 hours . weight 10%"), ("Sanitation, Plumbing Design and Installation", "6 hours . weight 40%"),
        ("Plumbing Code", "2 hours . weight 10%"), ("Practical Problems", "6 hours . weight 40%"),
    ):
        see(rf"^{subject}$", scroll=True, timeout=120)
        see(rf"^\d+ questions . {time_and_weight}$", scroll=True, after=rf"^{subject}$", timeout=120)
    shot("board-more")
    step("the board exam simulation shows the four subjects with their hours and weights")
    tap(see(r"^Start Plumbing Arithmetic$", scroll=True, timeout=120))
    before, since = clock(), time.time()
    assert 7100 < before <= 7200, before
    see(r"^Pace: \d+:\d+ for each open question$", scroll=True)
    shot("board-question")
    tap(see(r"^Option A\.", scroll=True, timeout=90))
    tap(see(r"^Check answer$"))
    see(r"^(Correct|Incorrect)\. ", scroll=True, timeout=90)
    see(r"^Explanation$", scroll=True)
    step("an answer is marked at once, with the explanation, while the two-hour clock runs")
    adb("shell", "am", "force-stop", PKG)
    time.sleep(25)
    home()
    see(r"^Board simulation: Plumbing Arithmetic$", scroll=True)
    shot("home-resume")
    tap(see(r"^Board exam simulation$", scroll=True))
    tap(see(r"^Resume: the clock is running$", scroll=True))
    now, passed = clock(), time.time() - since
    assert abs((before - now) - passed) < 15, f"{before} s, then {now} s after {passed:.0f} s"
    see(r"^1 of \d+ answered", scroll=True, timeout=90)
    step(f"the clock ran on while the app was closed ({before} s, then {now} s after {passed:.0f} s)")
    submit_exam()
    shot("board-results")
    tap(see(r"^Home$", scroll=True))
    see(r"^1 of 4 subjects done$", scroll=True)
    tap(see(r"^Board exam simulation$", scroll=True))
    see(r"^Take it again$", scroll=True)
    see(r"^Latest result: ", scroll=True)
    shot("board-after")
    still_offline()
    step("the result is kept with its subject, and the network was off throughout")
    if int(API) >= 29:
        adb("shell", "am", "force-stop", PKG)
        adb("shell", "cmd", "uimode", "night", "yes")
        home()
        shot("home-dark")
        tap(see(r"^Board exam simulation$", scroll=True))
        see(r"^Board hours$")
        shot("board-dark")
        adb("shell", "cmd", "uimode", "night", "no")


def sync():
    out = adb("install", APK)
    assert "Success" in out, out
    launch()  # it looks for new questions by itself, so the newer pack may already be there
    see(r"practice questions .* pack v\d+", timeout=90)
    tap(see(r"^Settings and updates$", scroll=True))
    for attempt in 1, 2, 3:
        tap(see(r"^Check for updates now$", scroll=True))
        try:
            said = see(r"Questions (are up to date|updated)", scroll=True, timeout=60)
            break
        except AssertionError as e:  # the server or the line may fail; the app says so, and its owner tries again
            if attempt == 3 or "Questions not updated" not in str(e):
                raise
            touched("the app said: " + re.search(r"Questions not updated[^']*", str(e)).group())
            time.sleep(20)
    message = said["text"] or said["desc"]
    shot("updated")
    adb("shell", "am", "force-stop", PKG)
    go_offline()
    launch()
    pattern = r"practice questions .* pack v(\d+)"
    found = int(re.search(pattern, see(pattern, timeout=90)["text"]).group(1))
    assert found > PACK["pack_version"], f"questions stayed at {found}; said {message}"
    shot("new-content-offline")
    tap(see(r"^Study by topic$", scroll=True))
    tap(see(r"^Start \d+ question", scroll=True))
    see(r"^Question 1 of")
    still_offline()
    step(f"new questions v{found} were downloaded and open without a network")


def drawing():
    """The live drawing on screen: its box and what it says to a screen reader."""
    return see(r"^Drawing", scroll=True)


def play_live():
    out = adb("install", APK)
    assert "Success" in out, out
    go_offline()
    home()
    tap(see(r"^Live diagrams$", scroll=True))
    see(r"^Drain slope and fall$", scroll=True)
    shot("live-diagrams")
    tap(see(r"^Height makes pressure$", scroll=True))
    before = drawing()
    assert "132 kPa" in before["desc"], before["desc"]  # 15 m of water less 1.5 m, times 9.81
    shot("live-pressure")
    x1, y1, x2, y2 = before["box"]
    w, h = x2 - x1, y2 - y1
    level = lambda m: int(y1 + h * (0.9 - m / 44 * 0.86))
    x = int(x1 + w * 0.28)
    adb("shell", "input", "swipe", str(x), str(level(15)), str(x), str(level(35)), "900")
    time.sleep(1)
    after = drawing()
    kpa = float(re.search(r"flowing: ([\d.]+) kPa", after["desc"]).group(1))
    assert abs(kpa - 9.81 * 33.5) < 25 and after["box"] == before["box"], (kpa, after, before)
    shot("live-pressure-dragged")
    step(f"a finger drags the tank up, the page stays put, and the gauge goes from 132 to {kpa:.0f} kPa")
    first = adb("exec-out", "screencap", "-p", binary=True)
    time.sleep(1)
    assert adb("exec-out", "screencap", "-p", binary=True) != first, "the drawing does not move"
    tap(see(r"^Pause$", scroll=True))
    see(r"^Play$")
    step("the drawing moves, and can be paused")
    tap(see(r"^Back$"))
    tap(see(r"^Why a trap needs a vent$", scroll=True))
    tap(see(r"^Blocked$", scroll=True))
    tap(see(r"^Flush upstairs$", scroll=True))
    see(r"^The water seal is gone", scroll=True)
    shot("live-trap")
    step("a blocked vent costs the trap its water seal")
    tap(see(r"^Back$"))
    tap(see(r"^Back$"))

    # The clock has an exam of its own. Each look at the screen takes seconds, so answering by hand
    # against the clock would test the speed of this machine, not the app.
    tap(see(r"^Live exam$", scroll=True))
    tap(see(r"^5 tasks$", scroll=True))
    tap(see(r"^1 minute each$", scroll=True))
    tap(see(r"^Start$", scroll=True))
    see(r"^Task 1 of 5$")
    left = lambda: int(re.search(r"\d+", see(r"^Time left: ")["desc"]).group())
    shot("live-exam")
    # The clock waits while the app is not in front: 25 s away may not be missing from it.
    before, since = left(), time.time()
    adb("shell", "input", "keyevent", "3")
    time.sleep(25)
    launch()
    now, passed = left(), time.time() - since
    assert before - now < passed - 18, f"{before} s, then {now} s after {passed:.0f} s, 25 of them away"
    step(f"the clock waits while the app is away ({before} s, then {now} s after {passed:.0f} s)")
    see(r"^Time is up\.", timeout=120, scroll=False)
    see(r"^Why$", scroll=True)
    shot("live-exam-time-up")
    step("a task left alone is marked when its time runs out, with the explanation")
    tap(see(r"^Back$"))  # to the home screen, where the unfinished exam has a card with the same title
    tap(see(r"^Live exam$", scroll=True, after=r"^Mock and random exams$"))
    tap(see(r"^5 tasks$", scroll=True))
    tap(see(r"^No clock$", scroll=True))
    tap(see(r"^Start$", scroll=True))
    right = ordered = 0
    for n in range(1, 6):
        see(rf"^Task {n} of 5$")
        knob = next((m for m in nodes() if match(m, r"^(More|Less): ") and m["on"]), None)
        if knob is None and any(match(m, r"^Drawing for this task") for m in nodes()):
            knob = see(r"^(More|Less): ", scroll=True)
        if knob:
            tap(knob)
        else:
            # Go by what the task asks for, not by the Check answer button: its label is reported as
            # switched on even while the button is off.
            asked = " ".join(m["text"] for m in nodes())
            letters = "ABCDE"[:5 if "Tap five letters" in asked else 4 if "Tap four letters" in asked else 1]
            for letter in letters:
                tap(see(rf"^Letter {letter},", scroll=True))
            if len(letters) > 1:
                see(rf"^Tapped: {', '.join(letters)}$", scroll=True)
                ordered += 1
        tap(see(r"^Check answer$"))
        said = see(r"^(Right!|Wrong\.)")["text"]
        right += said.startswith("Right!")
        see(r"^Why$", scroll=True)
        shot(f"live-task-{n}")
        tap(see(r"^Next task$" if n < 5 else r"^See your score$"))
    see(r"^Live exam result$")
    see(rf"^{right} of 5 right$", scroll=True)
    time.sleep(2)
    shot("live-result")
    step(f"five tasks answered on the drawings and marked at once ({right} right; {ordered} asked for letters in order)")
    adb("shell", "am", "force-stop", PKG)
    home()
    see(r"^Live exam \W 1 of 5 tasks done", scroll=True)
    tap(see(r"^History and progress$", scroll=True))
    see(r"^Live exams$", scroll=True)
    tap(see(rf"^{right} of 5 right$", scroll=True))
    see(r"^Your answers$", scroll=True)
    still_offline()
    step("after a force-stop the exam left halfway is offered again, and the finished one opens from the history")


def start_exam():
    tap(see(r"^Mock and random exams$", scroll=True))
    tap(see(r"^Start random exam$", scroll=True))
    see(r"^All questions$", timeout=90)


def submit_exam():
    tap(see(r"^All questions$", timeout=90))
    tap(see(r"^Submit exam$", timeout=90))
    see(r"^Submit your exam\?$", timeout=90)
    tap(see(r"^Submit$", timeout=90))
    see(r"practice pass mark", scroll=True)


net = {}
W, H = map(int, re.findall(r"(\d+)x(\d+)", adb("shell", "wm", "size"))[-1])
ANDROID = adb("shell", "getprop", "ro.build.version.release").strip()
adb("logcat", "-G", "16M")
try:
    if OLD in ("board", "live", "sync"):
        dict(board=board, live=play_live, sync=sync)[OLD]()
        finish()
        sys.exit(0)
    out = adb("install", OLD)
    assert "Success" in out, out
    old_project()
    old_home()
    start_exam()
    tap(see(r"^Option A\.", scroll=True, timeout=90))
    submit_exam()
    step("an exam is finished in the published version")

    adb("shell", "am", "force-stop", PKG)
    kept, library = databases(), library_file()
    assert "library.db" in kept and len(library) >= 2, f"{kept} {library}"
    out = adb("install", "-r", APK)
    assert "Success" in out, out
    home()
    assert not any(match(n, r"HVAC|Dashboard") for n in nodes()), "the library is still offered"
    shot("home")
    step(f"the new version installs over it and loads {PACK['question_count']} questions")
    tap(see(r"^History and progress$", scroll=True))
    see(r"^Your first exam\.", scroll=True)
    step("the earlier exam is still in the history")

    adb("shell", "am", "force-stop", PKG)
    go_offline()
    home()
    assert kept <= databases(), f"{kept} before the update, {databases()} after"
    assert library_file() == library, f"the old library file changed: {library} before, {library_file()} after"
    step(f"the network is off, the app opens on the reviewer, and the older files are all there ({', '.join(sorted(kept))}), the library's byte for byte")
    see(r"[Nn]ot affiliated", scroll=True)

    tap(see(r"^Study by topic$", scroll=True))
    tap(see(r"^Start \d+ question", scroll=True))
    see(r"^Question 1 of")
    tap(see(r"^Option A\.", scroll=True))
    tap(see(r"^Check answer$", scroll=True))
    see(r"^Explanation$", scroll=True)
    step("study: answer checked with explanation")
    adb("shell", "am", "force-stop", PKG)
    home()
    tap(see(r"^Resume$", scroll=True, after=r"^Practice \W question"))
    see(r"^Question 1 of")
    step("study session survives a force-stop")
    tap(see(r"^Back$"))

    start_exam()
    see(r"^Time left")
    right = wrong = 0
    shown = set()
    while wrong == 0 or (right + wrong < 8 and not {"right", "wrong", "worked"} <= shown):
        assert right + wrong < 12, "option A was never wrong"
        tap(see(r"^Option A\.", scroll=True, timeout=90))
        tap(see(r"^Check answer$"))
        verdict = see(r"^(Correct|Incorrect)\. ", scroll=True, timeout=90)["text"]
        ok = verdict.startswith("Correct")
        right, wrong = right + ok, wrong + (not ok)
        kind = "right" if ok else "wrong"
        if kind not in shown:
            shot(f"exam-{kind}")
        shown.add(kind)
        see(r"^Explanation$", scroll=True)
        if not ok and "worked" not in shown and any(match(n, r"^Given$|^Formula$|^Solution$") for n in nodes()):
            shot("exam-wrong-worked-solution")
            shown.add("worked")
        tap(see(r"^Next$"))
    step(f"exam: {right + wrong} answers marked at once with the explanation ({right} right, {wrong} wrong)")
    done = rf"^{right + wrong} of \d+ answered"
    see(done, scroll=True, timeout=90)
    adb("shell", "am", "force-stop", PKG)
    home()
    tap(see(r"^Resume$", scroll=True, timeout=90, after=r"^Exam \W question"))
    line = see(done, scroll=True, timeout=90)["text"]
    assert (not right or f"{right} correct" in line) and f"{wrong} wrong" in line, line
    step("the running score survives a force-stop")
    tap(see(r"^All questions$", timeout=90))
    see(r"^Question 1, (correct|wrong)", timeout=90)
    shot("exam-question-list")
    tap(see(r"^Close$", timeout=90))
    submit_exam()
    shot("results")
    see(r"^By topic$", scroll=True)
    step("submitting shows results by topic")

    adb("shell", "am", "force-stop", PKG)
    home()
    tap(see(r"^History and progress$", scroll=True))
    see(r"pass mark", scroll=True)
    assert not any(match(n, r"^Your first exam\.|No exams finished yet") for n in nodes()), "history was lost"
    shot("history")
    still_offline()
    step("both exams are in the history, and the network was off throughout")
    finish()
except Exception as e:
    finish(f"{type(e).__name__}: {e}")
