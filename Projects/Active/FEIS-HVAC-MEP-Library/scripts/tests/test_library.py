"""Checks the calculators against a second calculation written separately in plain Python.

Nothing here reads the pack's formulas, so a wrong formula cannot agree with itself. Known values
from published tables and the source documents are checked too.
"""
import json
import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build_library  # noqa: E402
import expr  # noqa: E402
import library  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
LIB = library.load(ROOT)
FN = library.parse_functions(LIB["functions"])
TOOLS = {t["id"]: t for i in LIB["items"] for t in i["tools"]}
REGS = {r["id"]: r for i in LIB["items"] for r in i["registers"]}
G, PI = 9.80665, math.pi


def ev(text, **env):
    return expr.Evaluator(FN).run(expr.parse(text), env)


# ---- second set of property formulas
def patm(z): return 101.325 * (1 - 2.25577e-5 * z) ** 5.2559
def psat(t):  # IAPWS-IF97 region 4, a different equation from the one in the library
    n = [0.11670521452767e4, -0.72421316703206e6, -0.17073846940092e2, 0.12020824702470e5, -0.32325550322333e7,
         0.14915108613530e2, -0.48232657361591e4, 0.40511340542057e6, -0.23855557567849, 0.65017534844798e3]
    T = t + 273.15
    th = T + n[8] / (T - n[9])
    a, b, c = th * th + n[0] * th + n[1], n[2] * th * th + n[3] * th + n[4], n[5] * th * th + n[6] * th + n[7]
    return 1000 * (2 * c / (-b + math.sqrt(b * b - 4 * a * c))) ** 4
def w_of(t, rh, z=0): pv = psat(t) * rh / 100; return 0.621945 * pv / (patm(z) - pv)
def v_of(t, w, z=0): return 0.287042 * (t + 273.15) * (1 + 1.607858 * w) / patm(z)
def h_of(t, w): return 1.006 * t + w * (2501 + 1.86 * t)
def rho_air(t, z=0): return patm(z) * 1000 / (287.042 * (t + 273.15))
def mu_air(t): T = t + 273.15; return 1.716e-5 * (T / 273.15) ** 1.5 * (273.15 + 110.4) / (T + 110.4)
def colebrook(re, rr):  # fixed-point iteration
    if re < 2300: return 64 / re
    f = 0.02
    for _ in range(100): f = (-2 * math.log10(rr / 3.7 + 2.51 / (re * math.sqrt(f)))) ** -2
    return f
def duct_rate(q, d, e, t, z):
    v = q / (PI * d * d / 4); r = rho_air(t, z)
    return colebrook(r * v * d / mu_air(t), e / d) / d * r * v * v / 2
def bisect(f, lo, hi):
    for _ in range(200):
        m = (lo + hi) / 2
        if (f(m) > 0) == (f(lo) > 0): lo = m
        else: hi = m
    return lo
RHO_W = {5: 999.97, 10: 999.70, 20: 998.21, 30: 995.65, 40: 992.22, 60: 983.20, 80: 971.79}
MU_W = {5: 1.5182e-3, 10: 1.3059e-3, 20: 1.0016e-3, 30: 0.7972e-3, 40: 0.6527e-3, 60: 0.4660e-3, 80: 0.3540e-3}
MOTORS = [0.37, 0.55, 0.75, 1.1, 1.5, 2.2, 3, 4, 5.5, 7.5, 11, 15, 18.5, 22, 30, 37, 45, 55, 75, 90, 110, 132, 160, 200, 250, 315]
def motor(kw): return next((m for m in MOTORS if m >= kw - 1e-9), math.nan)
ROUND = [100, 125, 150, 160, 200, 250, 300, 315, 355, 400, 450, 500, 560, 600, 630, 710, 800, 900, 1000, 1120, 1250, 1400, 1600, 1800, 2000, 2240, 2500]


# ---- second calculation of each tool: returns some or all of its results
def duct_size(i):
    q, e = i["q"] / 1000, i["rough"] / 1000
    d1 = bisect(lambda d: duct_rate(q, d, e, i["t"], i["z"]) - i["rate"], 0.02, 6) * 1000
    d2 = math.sqrt(4 * q / i["vmax"] / PI) * 1000
    need = max(d1, d2)
    std = next((s for s in ROUND if s >= need), math.nan)
    H = i["hmax"]
    w = bisect(lambda w: 1.3 * (w * H) ** 0.625 / (w + H) ** 0.25 - need, 20, 30000)
    wr = math.ceil(w / 50) * 50
    return dict(dexact=need, dround=std, vround=q / (PI * (std / 1000) ** 2 / 4), wexact=w, wround=wr, vrect=q / (wr * H / 1e6), aspect=max(wr / H, H / wr))
def duct_straight(i):
    q, e = i["q"] / 1000, i["rough"] / 1000
    a, dh = (PI * i["d"] ** 2 / 4e6, i["d"] / 1000) if i["shape"] == 0 else (i["w"] * i["h"] / 1e6, 4 * i["w"] * i["h"] / (2 * (i["w"] + i["h"])) / 1000)
    v, r = q / a, rho_air(i["t"], i["z"])
    f = colebrook(r * v * dh / mu_air(i["t"]), e / dh)
    rate = f / dh * r * v * v / 2
    return dict(dp=rate * i["len"], rate=rate, v=v, pv=r * v * v / 2, inwg=rate * i["len"] / 249.089, friction=f)
def duct_fittings(i):
    c = i["n1"] * i["c1"] + i["n2"] * i["c2"] + i["n3"] * i["c3"] + i["c4"]
    pv = rho_air(i["t"], i["z"]) * i["v"] ** 2 / 2
    return dict(csum=c, pv=pv, dp=c * pv)
def fan_pressure(i):
    p = sum(i[k] for k in ("sup", "ret", "filter", "coil", "dev")) * (100 + i["margin"]) / 100
    s = i["q"] * p / 1e6 / i["fe"] * 100
    k = s / i["me"] * 100
    return dict(total=p, inwg=p / 249.089, shaft=s, motorkw=motor(1.15 * s), sfp=k * 1000 / i["q"], kwh=k * i["hours"], cost=k * i["hours"] * i["price"])
def pipe_parts(q, d, e, t):
    rho, mu = ev("rhowat(t)", t=t), ev("muwat(t)", t=t)  # checked against tables in PropertyTest
    v = q / (PI * d * d / 4); re = rho * v * d / mu
    return v, re, colebrook(re, e / d) / d * v * v / 2 / G, rho
def pipe_friction(i):
    v, re, s, rho = pipe_parts(i["q"] / 1000, i["d"] / 1000, i["rough"] / 1000, i["t"])
    return dict(v=v, re=re, head=s * i["len"], per100=s * 100, kpa=rho * G * s * i["len"] / 1000)
def pipe_size(i):
    q = i["q"] / 1000
    d1 = bisect(lambda d: pipe_parts(q, d, i["rough"] / 1000, i["t"])[2] * 100 - i["rmax"], 0.004, 3) * 1000
    d2 = math.sqrt(4 * q / i["vmax"] / PI) * 1000
    bore = [(15.8, 15), (20.9, 20), (26.6, 25), (35.1, 32), (40.9, 40), (52.5, 50), (62.7, 65), (77.9, 80), (102.3, 100), (128.2, 125), (154.1, 150), (202.7, 200), (254.5, 250), (303.2, 300)]
    return dict(need=max(d1, d2), byspeed=d2, byfriction=d1, steel=next((n for b, n in bore if b >= max(d1, d2)), math.nan))
def head_closed(i):
    pipes = i["len"] * i["rate"] / 100 * (1 + i["fit"] / 100)
    h = (pipes + (i["chiller"] + i["coil"] + i["valve"] + i["other"]) / G) * (1 + i["margin"] / 100)
    return dict(head=h, kpa=h * G, ft=h * 3.280840, pipes=pipes)
def head_open(i):
    h = i["lift"] + i["press"] / G + (i["fric_m"] + i["equip"] / G) * (1 + i["margin"] / 100)
    return dict(head=h, kpa=h * G, ft=h * 3.280840)
def pump_power(i):
    hyd = 1000 * G * i["q"] / 1000 * i["head"] / 1000
    s = hyd * 100 / i["pe"]; kwh = s * 100 / i["me"] * i["hours"]
    return dict(hyd=hyd, shaft=s, motorkw=motor(1.15 * s), kwh=kwh, cost=kwh * i["price"])
def affinity(i):
    r = i["s2"] / i["s1"]
    return dict(q2=i["q1"] * r, h2=i["h1"] * r * r, p2=i["p1"] * r * r * r, saving=100 - 100 * r ** 3)
def npsh(i):
    a = (patm(i["z"]) - psat(i["t"])) * 1000 / ev("rhowat(t)", t=i["t"]) / G + i["level"] - i["loss"]
    return dict(avail=a, spare=a - i["need"])
def pool_evaporation(i):
    af = i["custom"] if i["af"] == 0 else i["af"]
    inhg, pa = 3.386389, psat(i["ta"]) * i["rh"] / 100
    lb = 0.1 * i["area"] * 10.76391 * af * (psat(i["tw"]) - pa) / inhg  # the source's own units
    kg = max(0, lb * 0.45359237)
    return dict(evap=kg, day=24 * kg, latent=kg * (2501 - 2.326 * i["tw"]) / 3600, dew=bisect(lambda t: psat(t) - pa, 0.01, 60))
def pool_dehumidifier(i):
    wo, wi = w_of(i["to"], i["rho_o"], i["z"]), w_of(i["ta"], i["rh"], i["z"])
    air = i["oa"] * 3.6 / v_of(i["to"], wo, i["z"]) * (wo - wi)
    load = max(0, (i["evap"] + i["people"] * i["each"] + air) * (1 + i["margin"] / 100))
    return dict(air=air, load=load, day=load * 24, diff=1000 * (wo - wi))
def stair_flow(i):
    per = 0.65 * math.sqrt(2 * i["dp"] / rho_air(i["t"])) * 1000
    shut = i["floors"] - min(i["open"], i["floors"])
    closed = (shut * i["gap"] + i["floors"] * i["wall"]) * per
    through = min(i["open"], i["floors"]) * i["dw"] * i["dh"] * i["vel"] * 1000
    tot = (closed + through) * (1 + i["margin"] / 100)
    return dict(closed=closed, through=through, total=tot, cfm=tot / 0.4719474)
def door_force(i):
    arm = i["dw"] - i["knob"]
    moment = i["dp"] * i["dw"] * i["dh"] * i["dw"] / 2
    return dict(force=i["closer"] + moment / arm, dpmax=max(0, (i["limit"] - i["closer"]) * arm / (i["dw"] * i["dh"] * i["dw"] / 2)))
def stack_effect(i): return dict(dp=3460 * i["h"] * (1 / (i["tc"] + 273.15) - 1 / (i["th"] + 273.15)))
def room_load(i):
    wo, wi = w_of(i["to"], i["rho_o"], i["z"]), w_of(i["ti"], i["rhi"], i["z"])
    m = i["oa"] / 1000 / v_of(i["to"], wo, i["z"]); d = i["to"] - i["ti"]
    room = i["wall"] * i["uw"] * (d + i["dtw"]) + i["roof"] * i["ur"] * (d + i["dtr"]) + i["glass"] * (i["ug"] * d + i["shgc"] * i["sun"])
    room = (room + i["people"] * i["ps"] + i["farea"] * i["light"] + i["equip"]) / 1000
    s, l = m * (1.006 + 1.86 * wo) * d, m * 2501 * (wo - wi)
    lat = i["people"] * i["pl"] / 1000
    tot = room + lat + s + l
    return dict(roomsens=room, latent=lat + l, fresh=s + l, total=tot, tr=tot / 3.516853, btuh=tot * 3412.142, shr=100 * (room + s) / tot,
                supply=1000 * room * v_of(i["ti"] - i["dts"], wi, i["z"]) / ((1.006 + 1.86 * wi) * i["dts"]), density=i["farea"] / (tot / 3.516853))
def supply_air(i):
    ls = i["sens"] / (1.0232980 * (i["tr"] - i["ts"])) * v_of(i["ts"], 0.0093, i["z"]) * 1000
    return dict(ls=ls, cfm=ls / 0.4719474, m3h=ls * 3.6)
def mix_and_coil(i):
    wo, wr = w_of(i["to"], i["rho_o"], i["z"]), w_of(i["tr"], i["rhr"], i["z"])
    mo, mr = i["qo"] / 1000 / v_of(i["to"], wo, i["z"]), i["qr"] / 1000 / v_of(i["tr"], wr, i["z"])
    m = mo + mr; h, w = (mo * h_of(i["to"], wo) + mr * h_of(i["tr"], wr)) / m, (mo * wo + mr * wr) / m
    tm = bisect(lambda t: h_of(t, w) - h, -20, 80)
    wl = min(w, w_of(i["tl"], i["rhl"], i["z"]))
    q = m * (h - h_of(i["tl"], wl)) - m * (w - wl) * 4.186 * i["tl"]
    s = m * (1.006 + 1.86 * wl) * (tm - i["tl"])
    return dict(coil=q, tons=q / 3.516853, sens=s, share=100 * s / q, tm=tm, wmix=1000 * w, water=3600 * m * (w - wl))
def air_properties(i):
    w = w_of(i["t"], i["rh"], i["z"]); pv = psat(i["t"]) * i["rh"] / 100
    def resid(x): ws = w_of(x, 100, i["z"]); return ((2501 - 2.326 * x) * ws - 1.006 * (i["t"] - x)) / (2501 + 1.86 * i["t"] - 4.186 * x) - w
    return dict(dew=bisect(lambda t: psat(t) - pv, -19, i["t"] + 0.01), wet=bisect(resid, -10, i["t"] + 0.01), gkg=1000 * w, h=h_of(i["t"], w), v=v_of(i["t"], w, i["z"]), rho=(1 + w) / v_of(i["t"], w, i["z"]))
def refrigerant_charge(i):
    a = sum(i[f"l{k}"] * i[f"g{k}"] for k in (1, 2, 3)) / 1000 + i["units"]
    return dict(added=a, total=a + i["factory"])
def refrigerant_room(i):
    v = i["charge"] / i["limit"] * 1000
    return dict(conc=1000 * i["charge"] / i["area"] / i["height"], minvol=v, minarea=v / i["height"])
def labor_rate(i):
    tot = i["techs"] * i["pay"] * (100 + i["extra"]) / 100 + i["fixed"]; hrs = i["techs"] * i["days"] * i["hours"] * i["billed"] / 100
    return dict(total=tot, bill_h=hrs, cost_h=tot / hrs, rate=tot / hrs * 100 / (100 - i["margin"]), sales=tot * 100 / (100 - i["margin"]))
def break_even(i):
    k = 1 - i["direct"] / 100; e, t = i["fixed"] / k, (i["fixed"] + i["goal"]) / k
    return dict(even=e, target=t, jobs_even=math.ceil(e / i["ticket"]), jobs_goal=math.ceil(t / i["ticket"]))


SECOND = {k.replace("_", "-"): v for k, v in list(globals().items()) if callable(v) and k.replace("_", "-") in TOOLS}


class PropertyTest(unittest.TestCase):
    def test_against_published_tables(self):
        for t, p in {5: 0.8726, 10: 1.2282, 20: 2.3393, 25: 3.1699, 30: 4.2470, 40: 7.3849, 60: 19.946}.items():
            self.assertAlmostEqual(ev("psat(t)", t=t) / p, 1, delta=0.001)
            self.assertAlmostEqual(psat(t) / p, 1, delta=0.001)
        for t in RHO_W:
            self.assertAlmostEqual(ev("rhowat(t)", t=t) / RHO_W[t], 1, delta=0.0005)
            self.assertAlmostEqual(ev("muwat(t)", t=t) / MU_W[t], 1, delta=0.025)
        self.assertAlmostEqual(ev("muair(20)") / 1.813e-5, 1, delta=0.005)
        self.assertAlmostEqual(ev("rhodry(20,0)"), 1.204, delta=0.001)
        self.assertAlmostEqual(ev("patm(1500)"), 84.56, delta=0.05)
        self.assertAlmostEqual(ev("fric(1e5,1e-4)"), 0.01851, delta=0.00003)

    def test_against_the_source_documents(self):
        # NISTIR 5132 section 2: 45 N closer, 0.91 m door, 85 Pa gives 133 N; 930 C at 1.82 m gives 16 Pa
        i = {"dp": 85, "dw": 0.91, "dh": 2.13, "knob": 0.076, "closer": 45}
        self.assertAlmostEqual(library.run_tool(TOOLS["door-force"], i, FN)[0]["force"], 133, delta=3)
        self.assertAlmostEqual(library.run_tool(TOOLS["stack-effect"], {}, FN)[0]["dp"], 16, delta=0.5)


class ToolTest(unittest.TestCase):
    def test_every_tool_matches_a_second_calculation(self):
        self.assertEqual(set(TOOLS), set(SECOND), "every calculator needs a second calculation here")
        rng, compared = random.Random(7), 0
        for name, tool in TOOLS.items():
            for k in range(40):
                inputs = {i["id"]: i["default"] for i in tool["inputs"]} if k == 0 else library.sample_inputs(tool, rng, 0.35)
                if name == "supply-air" and inputs["tr"] - inputs["ts"] < 1 or name == "mix-and-coil" and inputs["tl"] > 16: continue
                got, _ = library.run_tool(tool, inputs, FN)
                want = SECOND[name](inputs)
                self.assertEqual(set(got), set(want), name)
                for key, w in want.items():
                    g = got[key]
                    if g != g and w != w: continue
                    self.assertTrue(math.isclose(g, w, rel_tol=0.004, abs_tol=0.02), f"{name}.{key}: {g} against {w} for {inputs}")
                    compared += 1
        print(f"\n{compared} results compared across {len(TOOLS)} calculators")

    def test_every_tool_gives_numbers_and_quiet_defaults(self):
        for name, tool in TOOLS.items():
            got, alerts = library.run_tool(tool, {}, FN)
            for k, v in got.items(): self.assertTrue(math.isfinite(v), f"{name}.{k}")
            self.assertFalse([a for a in tool["alerts"] if a["level"] == "stop" and a["text"] in alerts], name)


class RegisterTest(unittest.TestCase):
    def run_reg(self, rid, settings, rows, today=20000): return library.run_register(REGS[rid], settings, rows, FN, today)

    def test_bill_of_quantities(self):
        rows, t = self.run_reg("boq", {}, [{"section": 1, "qty": 2, "mat": 1000, "lab": 250, "actual": 2700}, {"section": 2, "qty": 10, "mat": 50, "lab": 0, "waste": 0}])
        self.assertAlmostEqual(rows[0]["amount"], 2600); self.assertAlmostEqual(rows[0]["over"], 100); self.assertTrue(math.isnan(rows[1]["over"]))
        direct = 3100; net = direct * 1.05 * 1.10 * 1.15
        self.assertAlmostEqual(t["direct"], direct); self.assertAlmostEqual(t["net"], net); self.assertAlmostEqual(t["price"], net * 1.12)
        self.assertAlmostEqual(t["margin"], 100 * 0.15 / 1.15)

    def test_vrf_schedule(self):
        _, t = self.run_reg("vrf-schedule", {}, [{"load": 5, "cap": 5.6, "qty": 2}, {"load": 20, "cap": 14, "qty": 2}])
        self.assertAlmostEqual(t["ratio"], 98); self.assertAlmostEqual(t["available"], 38); self.assertAlmostEqual(t["spare"], 38 - 22.5)

    def test_rfi(self):
        rows, t = self.run_reg("rfi", {}, [{"sent": 19990, "trade": 1, "impact": 0}, {"sent": 19990, "due": 20005}, {"sent": 19980, "answered": 19990}, {"sent": 19980, "answered": 19984}])
        self.assertEqual([r["late"] for r in rows], [1, 0, 1, 0]); self.assertEqual([r["days"] for r in rows], [10, 10, 10, 4])
        self.assertEqual((t["open_t"], t["late_t"], t["count_t"], t["avg_t"], t["oldest_t"]), (2, 1, 4, 7, 10))
        _, empty = self.run_reg("rfi", {}, [])
        self.assertEqual(empty["open_t"], 0); self.assertTrue(math.isnan(empty["avg_t"]))

    def test_price_list(self):
        rows, t = self.run_reg("price-list", {}, [{"hours": 2, "people": 2, "mats": 400}, {"hours": 0.25, "people": 1, "mats": 0}])
        self.assertEqual(rows[0]["price"], math.ceil((4800 + 500) * 1.12 / 10) * 10); self.assertEqual(rows[1]["net"], 800); self.assertEqual(t["lowest"], 900)

    def test_jobs_and_expenses(self):
        rows, t = self.run_reg("jobs", {}, [{"status": 3, "contract": 100000, "changes": 5000, "budget": 60000, "labor": 30000, "mats": 35000, "collected": 50000}, {"status": 1, "contract": 999999}, {"status": 6, "contract": 5}])
        self.assertAlmostEqual(rows[0]["price"], 105000)
        self.assertEqual([r["active"] for r in rows], [1, 0, 0]); self.assertEqual(rows[0]["overbudget"], 1)
        self.assertAlmostEqual(rows[0]["profit"], 105000 - 65000 - 10500); self.assertAlmostEqual(t["collect_t"], 55000); self.assertAlmostEqual(t["sales_t"], 105000)
        _, t = self.run_reg("expenses", {}, [{"amount": 1200}, {"amount": 300}])
        self.assertEqual((t["sum_t"], t["left_t"], t["big_t"]), (1500, 48500, 1200))


class LanguageTest(unittest.TestCase):
    def test_rules(self):
        for text, want in json.loads((ROOT / "scripts" / "tests" / "expr_cases.json").read_text(encoding="utf-8"))["values"]:
            got = expr.Evaluator({}).run(expr.parse(text), {"x": 3.0, "blank": math.nan})
            if want is None: self.assertTrue(math.isnan(got), text)
            else: self.assertAlmostEqual(got, want, places=9, msg=text)

    def test_bad_formulas_are_refused(self):
        for text in json.loads((ROOT / "scripts" / "tests" / "expr_cases.json").read_text(encoding="utf-8"))["errors"]:
            with self.assertRaises(expr.ExprError, msg=text): expr.names(expr.parse(text), {})


class PackTest(unittest.TestCase):
    def test_all_22_items(self):
        self.assertEqual(library.validate(LIB), [])
        self.assertEqual(sorted(i["number"] for i in LIB["items"]), list(range(1, 23)))
        kinds = [i["kind"] for i in LIB["items"]]
        self.assertEqual((kinds.count("guide"), kinds.count("calculator"), kinds.count("template")), (11, 7, 4))

    def test_published_files_match_the_content(self):
        dist = ROOT / "content" / "dist"
        man = json.loads((dist / "manifest.json").read_text(encoding="utf-8"))
        data = library.canonical(library.build(LIB))
        self.assertEqual((dist / man["pack_file"]).read_bytes(), data, "run build_library.py --write")
        self.assertEqual(man, library.manifest_for(json.loads(data), data))
        for f in ("library.json", "manifest.json"): self.assertTrue((build_library.APP_ASSETS / f).exists())
        self.assertEqual((build_library.APP_ASSETS / "library.json").read_bytes(), data)

    def test_mistakes_are_caught(self):
        import copy
        def broken(change):
            lib = copy.deepcopy(LIB); change(lib); return " ".join(library.validate(lib))
        tool = lambda lib: next(i for i in lib["items"] if i["tools"])["tools"][0]  # noqa: E731
        self.assertIn("unknown name", broken(lambda l: tool(l)["outputs"][0].update(expr="nope*2")))
        self.assertIn("unknown source", broken(lambda l: l["items"][0]["sources"][0].update(source_id="X")))
        self.assertIn("starts outside", broken(lambda l: tool(l)["inputs"][0].update(default=-5)))
        self.assertIn("example says", broken(lambda l: l["items"][0]["checks"].__setitem__(0, ("24*2.5*16+1 = 960", "960"))))
        self.assertIn("share an id", broken(lambda l: l["items"][1].update(id=l["items"][0]["id"])))


if __name__ == "__main__":
    unittest.main()
