"""Stage 1 checks: safe records, real dates, MEPF punchlists, the owner working alone.

usage: python verify/stage1_test.py [BUILD5_FOLDER]     needs: pip install playwright pillow
BUILD5_FOLDER is a copy of the app at commit 016e4cf. With it, the carry-over from build 5 is checked too.
"""
import functools
import http.server
import io
import os
import pathlib
import sys
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

NEW = pathlib.Path(__file__).resolve().parent.parent
OLD = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
SHOTS = os.environ.get("SHOTS")
root = {"dir": NEW}
results = []


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(root["dir"]), **k)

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


def jpg(w=2400, h=1800, noise=True):
    im = Image.frombytes("RGB", (w // 4, h // 4), os.urandom(w // 4 * (h // 4) * 3)).resize((w, h)) if noise else Image.new("RGB", (w, h), "teal")
    b = io.BytesIO()
    im.save(b, "JPEG", quality=85)
    return {"name": "p.jpg", "mimeType": "image/jpeg", "buffer": b.getvalue()}


def start(browser, **k):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, **k)
    pg = ctx.new_page()
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.goto(URL)
    pg.wait_for_selector("#app h1")
    return pg


def reload(pg):
    pg.reload()
    pg.wait_for_selector("#app h1")


def owner(pg):
    pg.click("[data-signin=u-owner]")
    pg.wait_for_selector("text=All floors")


def shot(pg, name, full=False):
    if SHOTS:
        pg.wait_for_timeout(250)
        pg.screenshot(path=f"{SHOTS}/{name}.png", full_page=full)


FLUSH = "DB.flush()"

with sync_playwright() as p:
    b = p.chromium.launch()

    # ---- dates -------------------------------------------------------------
    pg = start(b, timezone_id="Asia/Manila")
    pg.clock.install(time="2026-12-27T02:00:00Z")
    reload(pg)
    owner(pg)
    sid = pg.evaluate("DB.create({type:'snag',place:'room-501',system:'sys-ac',problem:'Leaking',state:'New',critical:true,due:5}).id")
    pg.evaluate(FLUSH)
    check("U01 due in 5 days today", pg.evaluate(f"[DB.byId('{sid}').due, DB.byId('{sid}').dueOn]"), [5, "2027-01-01"])
    sample = pg.evaluate("DB.byId('s8').due")
    pg.clock.set_system_time("2027-01-01T15:59:00Z")
    reload(pg)
    check("U01 not late at 23:59 on the due day", pg.evaluate(f"DB.byId('{sid}').due"), 0)
    pg.clock.set_system_time("2027-01-01T16:01:00Z")
    reload(pg)
    check("U01 one day late just after midnight in Manila", pg.evaluate(f"DB.byId('{sid}').due"), -1)
    pg.evaluate("location.hash='#!folder/app-owner/snags'")
    check("U01 the list says so", pg.locator("text=1 days late").count() >= 1)
    check("U01 the sample stays fresh", pg.evaluate("DB.byId('s8').due"), sample)
    pg.context.close()

    # ---- many photos, restart, offline --------------------------------------
    pg = start(b)
    owner(pg)
    n = 1000
    pg.evaluate("""async (n) => {
      for (let i = 0; i < n; i++) {
        const bytes = new Uint8Array(200 * 1024); crypto.getRandomValues(bytes.subarray(0, 65536)); bytes[1000] = i % 256;
        DB.create({type:'snag',place:'room-502',system:'sys-ac',problem:'many '+i,state:'New',due:1,photo:DB.addPhoto(new Blob([bytes],{type:'image/jpeg'}))});
        if (i % 50 === 49) await DB.flush();
      } return DB.flush(); }""", n)
    reload(pg)
    check("U02 1,000 items with 200 KB photos survive a restart", pg.evaluate("""async () => {
      const s = DB.of('snag').filter(x => /^many /.test(x.problem)); let whole = 0;
      for (const x of s) { const f = await DB.photo(x.photo); if (f && f.size === 200 * 1024) whole++; } return [s.length, whole]; }"""), [n, n])
    pg.context.close()

    # ---- a save that fails ---------------------------------------------------
    pg = start(b)
    owner(pg)
    before = pg.evaluate("DB.of('snag').length")
    pg.evaluate("location.hash='#!report/app-owner'")
    pg.select_option("#rp-place", "room-503")
    pg.select_option("#rp-system", "sys-light")
    pg.check("input[value='Not working']")
    pg.set_input_files("#rp-photo", jpg())
    pg.evaluate("""() => { const put = IDBObjectStore.prototype.put; window.fixPut = () => { IDBObjectStore.prototype.put = put; };
      IDBObjectStore.prototype.put = function () { throw new DOMException('full', 'QuotaExceededError'); }; }""")
    pg.click("text=Send")
    try:
        pg.wait_for_function("/Not saved/.test(document.querySelector('#toast').textContent)", timeout=8000)
    except Exception:
        pass
    check("U03 the message says it was not saved", pg.inner_text("#toast"), "Not saved. Free some space, then try again")
    check("U03 the form keeps what was typed", pg.evaluate("[document.querySelector('#rp-place').value, document.querySelector('#rp-system').value, document.querySelector('#rp-photo').files.length]"), ["room-503", "sys-light", 1])
    check("U03 nothing half-saved is left on screen", pg.evaluate("DB.of('snag').length"), before)
    pg.evaluate("fixPut()")
    pg.click("text=Send")
    pg.wait_for_selector("text=All floors")
    reload(pg)
    new = pg.evaluate("DB.of('snag').filter(s => s.place === 'room-503')")
    check("U03 trying again saves it once", len(new), 1)
    size = pg.evaluate("""async (id) => { const f = await DB.photo(id); const i = await createImageBitmap(f); return [i.width, i.height, f.type]; }""", new[0]["photo"])
    check("photo stored at 1,280 px", size, [1280, 960, "image/jpeg"])
    pg.context.set_offline(True)
    pg.evaluate("DB.move('s2', {state:'Assigned'}, {move:'Assign', state:'Assigned'})")
    check("U05 saves with no network", pg.evaluate(FLUSH))
    pg.context.set_offline(False)
    reload(pg)
    check("U05 still there after a restart", pg.evaluate("DB.byId('s2').state"), "Assigned")
    check("no script errors", pg.errors, [])
    pg.context.close()

    # ---- the owner alone: one snag from report to closed -----------------------
    pg = start(b)
    owner(pg)
    shot(pg, "1-owner-home", True)
    pg.evaluate("location.hash='#!record/s2/app-owner/snags'")
    check("owner sees only the short path on a new snag", pg.locator(".record-actions .action-btn").all_inner_texts(), ["Fixed", "Not a snag"])
    pg.click(".record-actions >> text=Fixed")
    pg.click(".needs-card >> text=Mechanical")
    pg.click(".needs-card >> text=Cancel")
    check("U06 no photo, no Fixed", pg.evaluate("DB.byId('s2').state"), "New")
    pg.click(".record-actions >> text=Fixed")
    pg.click(".needs-card >> text=Mechanical")
    with pg.expect_file_chooser() as fc:
        pg.click(".needs-card >> text=Take or pick a photo")
    check("U06 an open camera has saved nothing", pg.evaluate("DB.byId('s2').state"), "New")
    fc.value.set_files(jpg(800, 600))
    pg.wait_for_selector(".record-actions >> text=Verify")
    pg.wait_for_function("document.querySelector('.record-photo img').naturalWidth > 0")
    check("Fixed names the trade", pg.evaluate("DB.byId('s2').fixedBy"), "Mechanical")
    shot(pg, "5-fixed-to-verify")
    pg.click(".record-actions >> text=Verify")
    pg.wait_for_function("document.querySelector('#toast').textContent === 'Verify'")   # shown only once stored
    reload(pg)
    check("lists keep their order after a restart", pg.evaluate("[DB.of('plant-item').map(x => x.id).join(), DB.of('area').map(x => x.id).join()]"), pg.evaluate("[PROPERTY.roofDeck.map(x => x.id).join(), PROPERTY.publicAreas.map(x => x.id).join()]"))
    check("Verify closes it, and it stays closed", pg.evaluate("DB.byId('s2').state"), "Closed")
    check("U06 no invented photo in the code", any("stub.png'" in f.read_text("utf-8") and f.name != "db.js" for f in (NEW / "src").glob("*.js")), False)

    # ---- MEPF punchlist on a room ----------------------------------------------
    pg.evaluate("location.hash='#!folder/app-owner/rooms'")
    pg.click("[data-floor='6']")
    check("rooms of one floor", pg.locator(".room-tile").count(), 25)
    shot(pg, "2-rooms")
    pg.click(".room-tile >> text=603")
    pg.wait_for_selector("text=Start punchlist")
    check("room 603 is released in the sample", pg.evaluate("DB.byId('room-603').state"), "Released")
    pg.click("text=Start punchlist")
    pg.wait_for_selector(".punchlist-screen")
    groups = pg.evaluate("PUNCHLISTS.room.groups.map(g => [g.group, g.items.length])")
    check("room checks by trade", groups, [["General", 7], ["Mechanical", 9], ["Electrical", 10], ["Plumbing", 11], ["Fire", 5], ["Data and locks", 4]])
    pg.click("[data-pl-group=Mechanical]")
    check("the trade filter shows only that trade", pg.locator(".pl-item").count(), 9)
    fail = "[data-item={}][data-value=Fail]"
    pg.click(fail.format("m-condensate"))
    pg.wait_for_selector(".pl-fail-row")
    snags = "DB.of('snag').filter(s => s.place === 'room-603').map(s => [s.problem, s.critical, s.state])"
    check("U21 a failed check makes one snag", pg.evaluate(snags), [["Condensate drains in a water pour test", False, "New"]])
    with pg.expect_file_chooser() as fc:
        pg.click("text=Add photo")
    fc.value.set_files(jpg(800, 600))
    pg.wait_for_selector("text=Change photo")
    pg.fill("textarea.pl-note", "Water stays in the tray")
    pg.click("[data-pl-group=Fire]")
    check("the first tap after typing works", pg.locator(".pl-item").count(), 5)
    shot(pg, "3-punchlist-fire")
    pg.click(fail.format("f-panel"))
    pg.wait_for_selector(".pl-small--on")
    check("a failed fire check is critical", pg.evaluate(snags)[1][1])
    check("U26 a critical snag takes the release back", pg.evaluate("DB.byId('room-603').state"), "Inspection Required")
    pg.click("[data-item=f-panel][data-value=Pass]")
    pg.click("text=Close it, marked by mistake")
    check("U22 changing Fail to Pass deals with its snag", pg.evaluate(snags)[1][2], "Closed")
    pg.click("[data-pl-group=Plumbing]")
    pg.click("[data-item=p-hot-time][data-value=Pass]")
    pg.fill("[data-item=p-hot-time][data-pl-value]", "42 s, 50 C")
    pg.click("[data-pl-group=Mechanical]")
    shot(pg, "4-punchlist-mechanical")
    pg.evaluate(FLUSH)
    reload(pg)
    pl = pg.evaluate("DB.of('punchlist')[0]")
    check("U27 half an inspection is kept after a restart", [pl["results"]["p-hot-time"]["value"], pl["results"]["m-condensate"]["note"], pl["state"]], ["42 s, 50 C", "Water stays in the tray", "In progress"])
    check("the note is on the snag", pg.evaluate("DB.of('snag').find(s => s.place === 'room-603').note"), "Water stays in the tray")
    check("not finished: cannot be completed", pg.locator(".pl-complete").is_disabled())
    pg.evaluate("""() => { const pl = DB.of('punchlist')[0], r = Object.assign({}, pl.results);
      SCREENS.checksOf(pl).forEach(g => g.items.forEach(i => { r[i.key] = r[i.key] && r[i.key].verdict ? r[i.key] : {verdict:'Pass'}; })); DB.move(pl.id, {results:r}, {move:'Pass'}); }""")
    pg.click("text=Mark complete")
    pg.wait_for_selector("text=45 pass · 1 fail")
    check("complete, and the open snag shows on the room", pg.locator("text=Open snags").count(), 1)

    # ---- MEPF punchlist on plant -------------------------------------------------
    sets = pg.evaluate("PROPERTY.machines.map(m => [m.id, SCREENS.placeOf(m.id).set])")
    check("each machine has its own checks", dict(sets), {"m-stp-blower": "pump", "m-chiller-1": "pump", "m-fire-pump": "firepump", "m-serv-lift": "lift", "m-gen-1": "electrical", "m-wpump-1": "pump", "m-potable-booster": "pump", "m-chw-makeup": "pump", "m-overhead-tank": "pump", "m-hz-heatpumps": "heatpump"})
    pg.evaluate("location.hash='#!folder/app-owner/plant'")
    shot(pg, "6-plant")
    pg.click("[aria-label='Open Fire pump']")
    pg.click("text=Start punchlist")
    pg.click(fail.format("w-power"))
    pg.wait_for_selector(".pl-fail-row")
    s = pg.evaluate("DB.of('snag').find(s => s.place === 'm-fire-pump')")
    check("a plant fault goes to its own system, critical", [s["system"], s["critical"], s["ref"]], ["sys-fire", True, "FPR-006"])
    pid = pg.evaluate("DB.create({type:'plant-item',name:'New unit',short:'New',location:'podium-l3',state:'Installed'}).id")
    pg.evaluate(f"location.hash='#!place/{pid}/app-owner/plant'")
    pg.click("text=Start punchlist")
    pg.click(".needs-card >> text=Heat pump")
    pg.wait_for_selector(".punchlist-screen")
    check("added plant is asked for its type once", pg.evaluate(f"SCREENS.placeOf('{pid}').set"), "heatpump")
    ids = pg.evaluate("Object.values(PUNCHLISTS).map(s => s.groups.flatMap(g => g.items.map(i => i.key)))")
    check("no check key is used twice in one list", [len(x) == len(set(x)) for x in ids], [True] * 7)
    csv = pg.evaluate("(DB.create({type:'snag',place:'room-504',system:'sys-door',problem:'=1+1',state:'New',due:1}), SCREENS.snagsCsv())")
    check("U29 the shared list is safe in a sheet", "\"'=1+1\"" in csv and csv.startswith('"No","Place"'))
    check("no script errors", pg.errors, [])

    # ---- the other positions keep their rules --------------------------------------
    pg.evaluate("DB.signIn('u-dino')")
    check("U08 a supervisor still cannot close", pg.evaluate("[ACCESS.can(DB.person(), DB.byId('s11'), 'Close'), ACCESS.can(DB.person(), DB.byId('s6'), 'Check'), ACCESS.can(DB.person(), DB.byId('s3'), 'Fixed'), ACCESS.sees(DB.person(), DB.byId('d-2')), ACCESS.opens(DB.person(), 'hotel')]"), [False, True, False, False, False])
    check("U08 nobody closes what he checked himself", pg.evaluate("""(() => { DB.move('s6', {state:'Verified'}, {move:'Check', by:'u-cora', state:'Verified'});
      return ['u-cora', 'u-sam'].map(i => ACCESS.can(DB.personById(i), DB.byId('s6'), 'Close')); })()"""), [False, True])
    check("U08 a supervisor cannot open another department's plant", pg.evaluate("['m-fire-pump','m-serv-lift'].map(i => ACCESS.seesPlace(DB.person(), SCREENS.placeOf(i)))"), [False, True])
    for who in ["ana/chief-engineer", "ben/area-manager", "cora/duty-engineer", "sam/service-manager", "dino/maintenance-supervisor", "ed/plant-supervisor", "rey/technician", "faye/admin-assistant"]:
        uid, pos = who.split("/")
        pg.evaluate(f"(DB.signIn('u-{uid}'), location.hash='#!home/{pos}')")
        pg.wait_for_selector(f".home[data-position={pos}]")
        for folder in pg.evaluate("[...document.querySelectorAll('.folders [data-folder]')].map(x => x.dataset.folder)"):
            pg.evaluate(f"location.hash='#!folder/{pos}/{folder}'")
            pg.wait_for_timeout(30)
            assert pg.locator("h1", has_text="No access").count() == 0, (pos, folder)
    check("U08 all eight positions open all their folders", pg.errors, [])
    pg.context.close()

    # ---- your own hotel ---------------------------------------------------------------
    pg = start(b, timezone_id="Asia/Manila")
    owner(pg)
    pg.evaluate("location.hash='#!folder/app-owner/hotel'")
    pg.click("text=Start with my hotel")
    check("asks for the last days first", pg.inner_text("#toast"), "Set both last days and tap Save first")
    pg.fill("[name=hotel]", "Test Hotel")
    pg.fill("[name=floors-2]", "2027-01-14")
    pg.fill("[name=soft-open]", "2027-02-23")
    pg.click("button.submit")
    pg.wait_for_function("DB.hasOwnDays()")
    pg.click("[data-owner=real]")
    pg.click(".needs-card >> [data-v=yes]")
    pg.wait_for_selector("text=All floors")
    pg.evaluate(FLUSH)
    reload(pg)
    check("own hotel: building kept, every sample result gone", pg.evaluate("""[DB.isReal(), DB.of('room').length, DB.of('room').filter(r => r.state !== 'Inspection Required').length, DB.of('test').filter(t => t.state !== 'Planned').length,
      DB.of('permit').filter(t => t.state !== 'To confirm').length, ['snag','post','purchase','file','decision','punchlist'].map(t => DB.of(t).length).join(), DB.all().filter(r => r.sample).length]"""), [True, 357, 0, 0, 0, "0,0,0,0,0,0", 0])
    check("own hotel: no Sample tag", pg.locator(".sample-tag:visible").count(), 0)
    check("own hotel: items follow the last day of their step", pg.evaluate("(() => { const s = PROPERTY.steps.map(x => x.daysFromToday); return [DB.byId('room-501').due === s[0], DB.byId('room-901').due === s[1], s[1] - s[0]]; })()"), [True, True, 40])
    check("own hotel: a gate with nothing in it says No data", pg.evaluate("GATES_LOGIC.gateState('team', DB.step()).state"), "No data")
    pg.evaluate("location.hash='#!folder/app-owner/hotel'")
    check("own hotel: no button can wipe it", pg.locator("[data-owner=restore],[data-owner=real]").count(), 0)
    pg.evaluate("location.hash='#!home/app-owner'")
    shot(pg, "7-own-hotel-home", True)
    check("no script errors", pg.errors, [])
    pg.context.close()

    # ---- coming from build 5 --------------------------------------------------------------
    if OLD:
        root["dir"] = OLD
        pg = start(b, timezone_id="Asia/Manila")
        pg.clock.install(time="2026-12-27T02:00:00Z")
        reload(pg)
        pg.evaluate("""() => { DB.signIn('u-owner'); DB.setSetup({name:'My Hotel'}, ['Hotel name changed']);
          const c = document.createElement('canvas'); c.width = 640; c.height = 480; c.getContext('2d').fillRect(0, 0, 300, 300); const ph = c.toDataURL('image/jpeg', .8);
          window.PH = ph; for (let i = 0; i < 20; i++) DB.create({type:'snag',place:'room-505',system:'sys-ac',problem:'old '+i,state:'New',due:5,reporter:'u-owner',photo:ph});
          DB.move('s6', {photoAfter:'stub.png'}, {move:'Done', by:'u-joel', state:'Completed'});
          DB.move('p-san', {due:9}, {move:'Renew', by:'u-faye', state:'To apply', due:9});
          const pl = DB.create({type:'punchlist',roomId:'room-601',inspector:'u-dino',state:'Complete',results:{'door-close':{verdict:'Pass'},'lights-all':{verdict:'Fail'}},custom:[]});
          localStorage.setItem('fbpois.comments.v1', JSON.stringify([{screen:'x',hash:'#!building',text:'keep me',at:new Date().toISOString()}])); }""")
        n = pg.evaluate("DB.all().length")
        root["dir"] = NEW
        pg.clock.set_system_time("2026-12-30T02:00:00Z")
        for turn in ("first", "second"):
            reload(pg)
            check(f"U04 {turn} start: nothing lost, nothing doubled", pg.evaluate("[DB.all().length, DB.of('snag').filter(s => /^old /.test(s.problem)).length, PROPERTY.name, COMMENTS.list()[0].text, DB.account().id]"), [n, 20, "My Hotel", "keep me", "u-owner"])
        check("U04 the date is counted from the day it was typed", pg.evaluate("[DB.of('snag').find(s => s.problem === 'old 3').dueOn, DB.of('snag').find(s => s.problem === 'old 3').due, DB.byId('p-san').dueOn]"), ["2027-01-01", 2, "2027-01-05"])
        check("U04 photos came over as files", pg.evaluate("(async () => { const f = await DB.photo(DB.of('snag').find(s => s.problem === 'old 3').photo); const i = await createImageBitmap(f); return [i.width, i.height]; })()"), [640, 480])
        check("U06 the invented photo is gone", pg.evaluate("DB.byId('s6').photoAfter === undefined"))
        check("a finished build 5 punchlist keeps its own checks", pg.evaluate("SCREENS.checksOf(DB.of('punchlist')[0]).flatMap(g => g.items.map(i => i.key))"), ["door-close", "lights-all"])
        check("U04 the old copy is still there, without photos", pg.evaluate("[JSON.parse(localStorage['fbpois.preopen.slice1.v2']).records.length, localStorage['fbpois.preopen.slice1.v2'].includes('data:image')]"), [n, False])
        check("no script errors", pg.errors, [])
        pg.context.close()
    b.close()

print(f"\n{sum(results)} passed, {len(results) - sum(results)} failed")
sys.exit(0 if all(results) else 1)
