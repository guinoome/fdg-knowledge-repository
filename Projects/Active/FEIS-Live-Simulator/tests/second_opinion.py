"""A second opinion on the water engine. It shares no code with the app and solves in another way.

Usage: python tests/second_opinion.py [seed]
Differences on purpose: Kell's water density, Buck's vapour pressure, Colebrook by Newton's method,
the working point by the secant method with a bracket, and the pump line written as a ratio to the middle point.
"""
import collections
import json
import math
import pathlib
import subprocess
import sys

G = 9.80665


def density(t):
    return (999.83952 + 16.945176 * t - 7.9870401e-3 * t**2 - 46.170461e-6 * t**3 + 105.56302e-9 * t**4 - 280.54253e-12 * t**5) / (1 + 16.879850e-3 * t)


def vapour(t):  # Buck (1996), kPa
    return 0.61121 * math.exp((18.678 - t / 234.5) * (t / (257.14 + t)))


def loss(q, d_mm, length, rough, t, k):
    if q == 0:
        return 0.0, 0.0
    d = d_mm / 1000
    v = 4 * q / 1000 / (math.pi * d * d)
    re = density(t) * v * d / (2.414e-5 * 10 ** (247.8 / (t + 133.15)))
    if re < 2300:
        f = 64 / re
    else:
        x = 7.0  # x = 1 / sqrt(f)
        for _ in range(50):
            inside = rough / d_mm / 3.7 + 2.51 * x / re
            step = (x + 2 * math.log10(inside)) / (1 + 2 / math.log(10) * 2.51 / re / inside)
            x -= step
            if abs(step) < 1e-13:
                break
        f = 1 / x**2
    return (f * length / d + k) * v * v / (2 * G), v


def second(case):
    i, system = {k: (None if v == "" else v) for k, v in case["inputs"].items()}, case["system"]
    s, rho = i["pumpSpeed"] / 100, density(i["temp"])
    power = math.log((i["h0"] - i["h2"]) / (i["h0"] - i["h1"])) / math.log(i["q2"] / i["q1"])

    def pump(q):
        return s * s * (i["h0"] - (i["h0"] - i["h1"]) * (q / s / i["q1"]) ** power)

    k = 0.9 * i["elbows"] + 0.2 * i["gates"] + i["otherK"]
    if "valve" in i:
        k += i["valveK"] * (100 / i["valve"]) ** 2
    rise = i.get("lift", i.get("tapHeight", 0))

    def need(q):
        extra = i["equipLoss"] * (q / i["equipFlow"]) ** 2 if system == "loop" else 0
        return rise + loss(q, i["bore"], i["length"], i["roughness"], i["temp"], k)[0] + extra

    end = s * i["q1"] * (i["h0"] / (i["h0"] - i["h1"])) ** (1 / power)
    if system == "tap":
        q = i["demand"]
        if q > end or pump(q) < need(q):
            return "short", {"short": None if q > end else need(q) - pump(q)}, {}, "over"
    else:
        if pump(0) <= rise:
            return "short", {"short": rise - pump(0)}, {}, "over"
        a, b = 0.0, end
        fa, fb = pump(a) - need(a), pump(b) - need(b)
        for n in range(200):
            q = (a * fb - b * fa) / (fb - fa) if n % 3 else (a + b) / 2
            y = pump(q) - need(q)
            if y > 0:
                a, fa = q, y
            else:
                b, fb = q, y
            if b - a < 1e-12 * end:
                break
        q = (a + b) / 2

    head, (_, v) = pump(q), loss(q, i["bore"], i["length"], i["roughness"], i["temp"], k)
    out, limit = {"flow": q, "head": head, "waterSpeed": v}, {}
    eff = i["bestEfficiency"] / 100 * (1 - (1 - q / s / i["bestFlow"]) ** 2)
    out["power"] = rho * G * q * head / 1e6 / eff / (i["motorEfficiency"] / 100) if eff > 0 and q > 0 else None
    out["costPerM3"] = None if out["power"] is None else out["power"] * i["price"] / (3.6 * q)
    air = 101.325 * (1 - 0.0000225577 * i["altitude"]) ** 5.2559 - vapour(i["temp"])
    if system == "loop":
        out["npsh"] = (air + i["inletPressure"]) * 1000 / rho / G
        out["flowNeeded"] = i["cooling"] / (rho / 1000 * 4.186 * i["deltaT"])
        limit["cooling"] = (q, out["flowNeeded"], "least")
    else:
        out["npsh"] = air * 1000 / rho / G + i["suctionLevel"] - loss(q, i["bore"], i["suctionLength"], i["roughness"], i["temp"], i["suctionK"])[0]
    if system == "tank":
        out["fillMinutes"] = i["tankVolume"] / q / 60
    if system == "tap":
        out["tapPressure"] = (head - need(q)) * rho * G / 1000
        limit["pressure"] = (out["tapPressure"], i["tapNeeded"], "least")
    limit["speed"] = (v, i["maxSpeed"], "most")
    limit["suction"] = None if i["npshNeeded"] is None else (out["npsh"], i["npshNeeded"] + i["npshMargin"], "least")
    limit["pump"] = (q, i["q2"] * s, "most-or-missing")
    results, close = {}, False
    for name, l in limit.items():
        if l is None:
            results[name] = "missing"
            continue
        have, wanted, rule = l
        close |= abs(have - wanted) <= 0.002 * max(abs(wanted), 1)
        good = have >= wanted if rule == "least" else have <= wanted
        results[name] = "within" if good else "missing" if rule == "most-or-missing" else "over"
    kinds = set(results.values())
    return "ok", out, results, None if close else "over" if "over" in kinds else "missing" if "missing" in kinds else "within"


def main():
    here = pathlib.Path(__file__).parent
    cases = json.loads(subprocess.run(["node", str(here / "random_cases.mjs"), *sys.argv[1:2]], capture_output=True, check=True, text=True, encoding="utf-8").stdout)
    worst, compared, wrong, kinds = collections.defaultdict(float), 0, [], collections.Counter()
    for n, case in enumerate(cases):
        status, values, results, verdict = second(case)
        kinds[f"{case['system']} {case['status']}"] += 1
        if status != case["status"]:
            wrong.append(f"case {n}: status {case['status']}, second program says {status}")
            continue
        for name, mine in values.items():
            app = case["values"].get(name)
            compared += 1
            if (app is None) != (mine is None):
                wrong.append(f"case {n} {name}: {app} against {mine}")
            elif mine is not None:
                # Vapour pressure formulas differ a little, so suction is compared in metres.
                gap = abs(app - mine) / 10 if name == "npsh" else abs(app - mine) / max(abs(mine), 0.5 if name in ("tapPressure", "short") else 1e-9)
                worst[name] = max(worst[name], gap)
                if gap > 0.001:
                    wrong.append(f"case {n} {name}: {app} against {mine}")
        if verdict is not None:
            compared += 1
            if verdict != case["verdict"] or any(results[c] != r for c, r in case["checks"] if results):
                wrong.append(f"case {n}: verdict {case['verdict']} {case['checks']} against {verdict} {results}")
    print(f"{len(cases)} random systems, {compared} answers compared, {len(wrong)} different")
    print("covered:", ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    print("largest gaps:", ", ".join(f"{k} {v:.4%}" for k, v in sorted(worst.items(), key=lambda x: -x[1])[:5]))
    print("\n".join(wrong[:12]))
    sys.exit(bool(wrong))


main()
