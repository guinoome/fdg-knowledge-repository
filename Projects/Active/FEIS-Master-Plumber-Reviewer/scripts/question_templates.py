"""Calculation templates that produce new practice questions with fresh numbers.

Each template is an original problem type written for this app and matched to the 1995
MPLE syllabus. It holds the wording, the worked solution, the usual mistakes (which
become the wrong options) and the source of the formula. Templates only compute; they
never claim to be, or copy, an examination question.

The answer is worked out twice: once here for the wording and steps, and once by the
separate function named in "fn" (mpr_content.CHECK_FUNCTIONS). A mismatch is an error.
"""

from __future__ import annotations

import math

RHO, G = 1000, 9.81
WATER = "Density of water = 1,000 kg/m^3; g = 9.81 m/s^2"


class Unsuitable(Exception):
    """These numbers make a poor question; the generator draws again."""


def num(x: float) -> str:
    """A given or intermediate number, without trailing zeros."""
    s = f"{x:,.6f}".rstrip("0").rstrip(".")
    return s


def sig(x: float, n: int = 3) -> str:
    """Rounded to n significant figures, thousands separated."""
    d = n - 1 - math.floor(math.log10(abs(x)))
    return f"{round(x, d):,.{max(d, 0)}f}"


def peso(x: float) -> str:
    return f"PHP {x:,.2f}"


def item(**k) -> dict:
    return k


# ---------------------------------------------------------------- sources

PRE = "SRC-OSX-PREALG2E"
UP1 = "SRC-OSX-UP1"
CP2 = "SRC-OSX-CP2E"
CMT = "SRC-OSX-CONTMATH"
ACC = "SRC-OSX-FINACC"
TRG = "SRC-OSX-AT2E"
NIST = "SRC-NIST-SP811"
VOL = "Section 9.6 (volume of solids)"
DEPTH = "Section 14.1, Eq. 14.4 (pressure at a depth)"
FLOWQ = "Section 14.5, Eq. 14.13 (flow rate = volume / time)"


# ---------------------------------------------------------------- Plumbing Arithmetic

def sphere_volume(r):
    d = r.choice([1.2, 1.5, 1.8, 2.0, 2.4, 2.5, 2.8, 3.2, 3.6, 4.0])
    rad = d / 2
    v = 4 / 3 * math.pi * rad ** 3
    return item(
        topic="arithmetic", subtopic="geometry", difficulty="intermediate", tags=["volume", "sphere", "tank"], syllabus="Plumbing Arithmetic, C. Geometry",
        text=f"A spherical water tank has an inside diameter of {num(d)} m. What volume of water does it hold when full?",
        answer=(v, f"{sig(v)} m^3"),
        wrong=[(v * 8, f"{sig(v * 8)} m^3", "This puts the diameter in place of the radius, which makes the volume eight times too large."),
               (math.pi * rad ** 3, f"{sig(math.pi * rad ** 3)} m^3", "This leaves out the factor 4/3."),
               (4 * math.pi * rad ** 2, f"{sig(4 * math.pi * rad ** 2)} m^3", "This is the surface area, 4 x pi x r^2, not the volume.")],
        given=[f"Inside diameter = {num(d)} m", f"Radius r = {num(rad)} m"], assumptions=["The tank is a full sphere"],
        formula="V = (4/3) x pi x r^3",
        steps=[f"r = {num(d)} / 2 = {num(rad)} m", f"V = (4/3) x pi x ({num(rad)})^3", f"V = {sig(v, 4)} m^3, or about {sig(v)} m^3"],
        explanation=f"Halve the diameter first, then use the sphere formula. The full tank holds about {sig(v)} m^3, which is {num(round(v * 1000, -1))} L.",
        fn="sphere_volume_m3", inputs={"d_m": d}, source=PRE, locator=VOL + ", box 'Volume and Surface Area of a Sphere'")


def cone_volume(r):
    d, h = r.choice([1.0, 1.2, 1.5, 1.8, 2.0, 2.4]), r.choice([0.6, 0.8, 0.9, 1.0, 1.2, 1.5])
    rad = d / 2
    v = math.pi * rad ** 2 * h / 3
    return item(
        topic="arithmetic", subtopic="geometry", difficulty="intermediate", tags=["volume", "cone", "tank"], syllabus="Plumbing Arithmetic, C. Geometry",
        text=f"The bottom of a settling tank is an inverted cone with a top diameter of {num(d)} m and a depth of {num(h)} m. What is the volume of the conical part?",
        answer=(v, f"{sig(v)} m^3"),
        wrong=[(v * 3, f"{sig(v * 3)} m^3", "This is the volume of a cylinder of the same size. A cone holds one third of it."),
               (v * 4, f"{sig(v * 4)} m^3", "This uses the diameter as the radius."),
               (v * 1.5, f"{sig(v * 1.5)} m^3", "This uses one half instead of one third.")],
        given=[f"Top diameter = {num(d)} m", f"Depth h = {num(h)} m"], assumptions=["Inside dimensions"],
        formula="V = (1/3) x pi x r^2 x h",
        steps=[f"r = {num(d)} / 2 = {num(rad)} m", f"V = (1/3) x pi x ({num(rad)})^2 x {num(h)}", f"V = {sig(v, 4)} m^3, or about {sig(v)} m^3"],
        explanation=f"A cone holds one third of the cylinder with the same diameter and depth, so the conical part holds about {sig(v)} m^3.",
        fn="cone_volume_m3", inputs={"d_m": d, "h_m": h}, source=PRE, locator=VOL + ", box 'Volume of a Cone'")


def cylinder_volume(r):
    d, h = r.choice([0.9, 1.0, 1.5, 1.6, 1.8, 2.0, 2.4, 3.0]), r.choice([1.5, 1.8, 2.4, 2.5, 3.0, 3.5])
    rad = d / 2
    v = math.pi * rad ** 2 * h
    return item(
        topic="arithmetic", subtopic="volume_and_capacity", difficulty="basic", tags=["volume", "cylinder", "tank"], syllabus="Plumbing Arithmetic, C. Geometry",
        text=f"A vertical cylindrical storage tank has an inside diameter of {num(d)} m and is filled to a depth of {num(h)} m. How much water is in it?",
        answer=(v, f"{sig(v)} m^3"),
        wrong=[(v * 4, f"{sig(v * 4)} m^3", "This uses the diameter as the radius, which makes the volume four times too large."),
               (math.pi * d * h, f"{sig(math.pi * d * h)} m^3", "This is the area of the wetted side wall, pi x d x h, not the volume."),
               (v / 3, f"{sig(v / 3)} m^3", "This is the volume of a cone. The factor 1/3 does not belong to a cylinder."),
               (d * d * h, f"{sig(d * d * h)} m^3", "This treats the tank as square.")],
        given=[f"Inside diameter = {num(d)} m", f"Water depth h = {num(h)} m"], assumptions=["The tank is a true cylinder"],
        formula="V = pi x r^2 x h",
        steps=[f"r = {num(d)} / 2 = {num(rad)} m", f"V = pi x ({num(rad)})^2 x {num(h)}", f"V = {sig(v, 4)} m^3, or about {sig(v)} m^3"],
        explanation=f"Multiply the circular base area by the water depth. The tank holds about {sig(v)} m^3, or {num(round(v * 1000, -1))} L.",
        fn="cylinder_volume_m3", inputs={"d_m": d, "h_m": h}, source=PRE, locator=VOL + ", V = pi r^2 h")


def water_depth(r):
    length, w = r.choice([1.5, 1.8, 2.0, 2.4, 2.5, 3.0]), r.choice([1.0, 1.2, 1.5, 1.6])
    vol = r.choice([1200, 1500, 1800, 2400, 2500, 3000, 3600, 4000])
    h = vol / 1000 / (length * w)
    if not 0.4 <= h <= 2.0:
        raise Unsuitable
    m3 = vol / 1000
    return item(
        topic="arithmetic", subtopic="volume_and_capacity", difficulty="intermediate", tags=["volume", "depth", "tank"], syllabus="Plumbing Arithmetic, C. Geometry",
        text=f"A rectangular tank is {num(length)} m long and {num(w)} m wide inside. How deep is the water when the tank holds {num(vol)} L?",
        answer=(h, f"{sig(h)} m"),
        wrong=[(m3 / length, f"{sig(m3 / length)} m", "This divides by the length only and forgets the width."),
               (m3 / (length + w), f"{sig(m3 / (length + w))} m", "This divides by the length plus the width. The base area is length times width."),
               (m3 / (2 * (length + w)), f"{sig(m3 / (2 * (length + w)))} m", "This divides by the perimeter of the base instead of its area."),
               (h * 2, f"{sig(h * 2)} m", "This is twice the depth: check the base area.")],
        given=[f"Base = {num(length)} m x {num(w)} m", f"Volume = {num(vol)} L = {num(m3)} m^3"], assumptions=["1 m^3 = 1,000 L", "Inside dimensions"],
        formula="V = L x W x h, so h = V / (L x W)",
        steps=[f"V = {num(vol)} / 1,000 = {num(m3)} m^3", f"Base area = {num(length)} x {num(w)} = {num(length * w)} m^2", f"h = {num(m3)} / {num(length * w)} = {sig(h)} m"],
        explanation=f"Change liters to cubic meters, then divide by the base area. The water is about {sig(h)} m deep.",
        fn="box_depth_m", inputs={"V_L": vol, "L_m": length, "W_m": w}, source=PRE, locator=VOL + ", V = LWH")


def simple_interest(r):
    p, rate, months = r.choice([50000, 80000, 120000, 150000, 200000, 250000]), r.choice([6, 8, 9, 10, 12]), r.choice([6, 9, 15, 18, 24, 30])
    t = months / 12
    i = p * rate / 100 * t
    return item(
        topic="arithmetic", subtopic="engineering_economy", difficulty="basic", tags=["simple interest", "finance"], syllabus="Plumbing Arithmetic, E. Financial Arithmetic",
        text=f"A plumbing contractor borrows {peso(p)} at {rate}% simple interest per year. How much interest is owed after {months} months?",
        answer=(i, peso(i)),
        wrong=[(p * rate / 100, peso(p * rate / 100), "This is the interest for exactly one year. The loan runs for a different time."),
               (p + i, peso(p + i), "This is the total to repay, principal plus interest. The question asks for the interest only."),
               (i * 12, peso(i * 12), "This uses the months as if they were years."),
               (i / 2, peso(i / 2), "This is half the interest owed: check the time in years.")],
        given=[f"Principal P = {peso(p)}", f"Rate r = {rate}% per year = {num(rate / 100)}", f"Time t = {months} months"], assumptions=["Simple interest: the principal does not change"],
        formula="I = P x r x t, with t in years",
        steps=[f"t = {months} / 12 = {num(t)} years", f"I = {num(p)} x {num(rate / 100)} x {num(t)}", f"I = {peso(i)}"],
        explanation=f"The rate is per year, so change the time to {num(t)} years first. The interest is {peso(i)}, and the total to repay is {peso(p + i)}.",
        fn="simple_interest", inputs={"P": p, "rate_pct": rate, "months": months}, source=CMT, locator="Section 6.3 (Simple Interest), formula I = P x r x t")


def compound_amount(r):
    p, rate = r.choice([50000, 80000, 100000, 150000, 200000]), r.choice([6, 8, 9, 10, 12])
    n, word = r.choice([(2, "semiannually"), (4, "quarterly"), (12, "monthly")])
    t = r.choice([2, 3, 4, 5])
    a = p * (1 + rate / 100 / n) ** (n * t)
    return item(
        topic="arithmetic", subtopic="engineering_economy", difficulty="advanced", tags=["compound interest", "finance"], syllabus="Plumbing Arithmetic, E. Financial Arithmetic",
        text=f"{peso(p)} is set aside for new equipment at {rate}% interest per year, compounded {word}. How much will it amount to after {t} years?",
        answer=(a, peso(a)),
        wrong=[(p * (1 + rate / 100 * t), peso(p * (1 + rate / 100 * t)), "This is simple interest. Compounding also earns interest on earlier interest."),
               (a - p, peso(a - p), "This is the interest earned only. The question asks for the total amount."),
               (p * (1 + rate / 100 / n) ** t, peso(p * (1 + rate / 100 / n) ** t), f"This compounds only {t} times. There are {n} periods in each year."),
               (p * (1 + rate / 100) ** (2 * t), peso(p * (1 + rate / 100) ** (2 * t)), "This does not divide the yearly rate by the number of periods in a year.")],
        given=[f"P = {peso(p)}", f"r = {rate}% per year = {num(rate / 100)}", f"n = {n} periods per year", f"t = {t} years"], assumptions=["No deposits or withdrawals in between"],
        formula="A = P x (1 + r/n)^(n x t)",
        steps=[f"Rate per period = {num(rate / 100)} / {n} = {num(rate / 100 / n)}", f"Number of periods = {n} x {t} = {n * t}", f"A = {num(p)} x (1 + {num(rate / 100 / n)})^({n * t})", f"A = {peso(a)}"],
        explanation=f"Use the rate and the count for each compounding period. The amount is {peso(a)}, of which {peso(a - p)} is interest.",
        fn="compound_amount", inputs={"P": p, "rate_pct": rate, "n": n, "years": t}, source=CMT, locator="Section 6.4 (Compound Interest), formula A = P(1 + r/n)^(nt)")


EQUIPMENT = ["pipe threading machine", "booster pump", "drain cleaning machine", "hydro-jetting unit", "pipe fusion machine"]


def depreciation(r):
    what, cost, life = r.choice(EQUIPMENT), r.choice([60000, 80000, 90000, 120000, 150000, 240000]), r.choice([5, 6, 8, 10])
    salvage = round(cost * r.choice([0.1, 0.15, 0.2]))
    dep = (cost - salvage) / life
    return item(
        topic="arithmetic", subtopic="engineering_economy", difficulty="basic", tags=["depreciation", "straight line", "finance"], syllabus="Plumbing Arithmetic, E. Financial Arithmetic",
        text=f"A {what} costs {peso(cost)} and will be worth {peso(salvage)} after {life} years. By the straight-line method, what is the depreciation each year?",
        answer=(dep, peso(dep)),
        wrong=[(cost / life, peso(cost / life), "This ignores the salvage value."),
               ((cost + salvage) / life, peso((cost + salvage) / life), "This adds the salvage value instead of subtracting it."),
               (cost - salvage, peso(cost - salvage), "This is the total depreciation over the whole life, not for one year."),
               (salvage / life, peso(salvage / life), "This spreads only the salvage value.")],
        given=[f"Cost = {peso(cost)}", f"Salvage value = {peso(salvage)}", f"Useful life = {life} years"], assumptions=["Equal depreciation every year"],
        formula="Yearly depreciation = (cost - salvage value) / useful life",
        steps=[f"Cost - salvage = {num(cost)} - {num(salvage)} = {num(cost - salvage)}", f"Depreciation = {num(cost - salvage)} / {life} = {peso(dep)} per year"],
        explanation=f"Only the value that is lost, {peso(cost - salvage)}, is spread over the {life} years: {peso(dep)} each year.",
        fn="straight_line", inputs={"cost": cost, "salvage": salvage, "life": life}, source=ACC, locator="Section 11.3, Table 11.2 (straight-line depreciation)")


def book_value(r):
    what, cost, life = r.choice(EQUIPMENT), r.choice([60000, 80000, 90000, 120000, 150000, 240000]), r.choice([5, 6, 8, 10])
    salvage, k = round(cost * r.choice([0.1, 0.15, 0.2])), r.choice([2, 3, 4])
    dep = (cost - salvage) / life
    bv = cost - k * dep
    return item(
        topic="arithmetic", subtopic="engineering_economy", difficulty="intermediate", tags=["book value", "depreciation", "finance"], syllabus="Plumbing Arithmetic, E. Financial Arithmetic",
        text=f"A {what} was bought for {peso(cost)}. Its salvage value is {peso(salvage)} after a useful life of {life} years. What is its book value after {k} years by the straight-line method?",
        answer=(bv, peso(bv)),
        wrong=[(k * dep, peso(k * dep), "This is the depreciation so far, not the value that remains."),
               (cost - k * cost / life, peso(cost - k * cost / life), "This ignores the salvage value when finding the yearly depreciation."),
               (bv - salvage, peso(bv - salvage), "This subtracts the salvage value a second time."),
               (cost - dep, peso(cost - dep), "This takes off only one year of depreciation.")],
        given=[f"Cost = {peso(cost)}", f"Salvage value = {peso(salvage)}", f"Useful life = {life} years", f"Age = {k} years"], assumptions=["Equal depreciation every year"],
        formula="Book value = cost - (years used) x (cost - salvage value) / useful life",
        steps=[f"Yearly depreciation = ({num(cost)} - {num(salvage)}) / {life} = {peso(dep)}", f"After {k} years: {k} x {num(round(dep, 2))} = {peso(k * dep)}", f"Book value = {num(cost)} - {num(round(k * dep, 2))} = {peso(bv)}"],
        explanation=f"The machine loses {peso(dep)} each year, so after {k} years it is still worth {peso(bv)} on the books.",
        fn="book_value", inputs={"cost": cost, "salvage": salvage, "life": life, "years": k}, source=ACC, locator="Section 11.3, Table 11.2 (straight-line depreciation)")


def offset_travel(r):
    s, ang = r.choice([200, 250, 300, 350, 400, 450, 500, 600]), r.choice([22.5, 30, 45, 60])
    rad = math.radians(ang)
    t = s / math.sin(rad)
    run = s / math.tan(rad)
    return item(
        topic="arithmetic", subtopic="trigonometry", difficulty="intermediate", tags=["pipe offset", "travel", "sine"], syllabus="Plumbing Arithmetic, B. Trigonometry",
        text=f"A pipe is offset by {s} mm with two {num(ang)}-degree fittings. What is the travel, the center-to-center length of the slanted piece?",
        answer=(t, f"{sig(t)} mm"),
        wrong=[(s * math.sin(rad), f"{sig(s * math.sin(rad))} mm", "This multiplies by the sine instead of dividing. The travel must be longer than the offset."),
               (s + run, f"{sig(s + run)} mm", "This adds the offset and the run. The slanted side is shorter than the two legs together."),
               (run, f"{sig(run)} mm", "This is the run (offset divided by the tangent), not the travel."),
               (s / math.cos(rad), f"{sig(s / math.cos(rad))} mm", "This uses the cosine. The offset is the side opposite the fitting angle, so the sine applies.")],
        given=[f"Offset (set) = {s} mm", f"Fitting angle = {num(ang)} degrees"], assumptions=["Center-to-center length, before fitting allowances"],
        formula="sin(angle) = offset / travel, so travel = offset / sin(angle)",
        steps=[f"sin {num(ang)} degrees = {math.sin(rad):.4f}", f"Travel = {s} / {math.sin(rad):.4f}", f"Travel = {sig(t, 4)} mm, or about {sig(t)} mm"],
        explanation=f"In the offset triangle the travel is the hypotenuse and the offset is opposite the fitting angle. Dividing by the sine gives about {sig(t)} mm. Subtract the fitting allowances to get the cut length.",
        fn="offset_travel_mm", inputs={"set_mm": s, "angle_deg": ang}, source=TRG, locator="Section 7.2 (sine = opposite / hypotenuse)")


def diagonal_run(r):
    a, b = r.choice([3, 4, 5, 6, 7, 8]), r.choice([2, 2.5, 4.5, 6, 9, 10, 12])
    if a == b:
        raise Unsuitable
    c = math.hypot(a, b)
    return item(
        topic="arithmetic", subtopic="geometry", difficulty="basic", tags=["pythagorean theorem", "pipe length"], syllabus="Plumbing Arithmetic, C. Geometry",
        text=f"A drain line crosses a rectangular floor from corner to corner. The floor measures {num(a)} m by {num(b)} m. How long is the line?",
        answer=(c, f"{sig(c)} m"),
        wrong=[(a + b, f"{sig(a + b)} m", "This follows the two walls. The diagonal is shorter."),
               ((a + b) / 2, f"{sig((a + b) / 2)} m", "This is the average of the two sides. The diagonal must be longer than either side."),
               (math.sqrt(abs(a * a - b * b)), f"{sig(math.sqrt(abs(a * a - b * b)))} m", "This subtracts the squares. The diagonal is the hypotenuse, so the squares are added."),
               (math.sqrt(a + b), f"{sig(math.sqrt(a + b))} m", "This forgets to square the sides first.")],
        given=[f"Sides = {num(a)} m and {num(b)} m"], assumptions=["The corners are square", "Slope is ignored"],
        formula="c^2 = a^2 + b^2",
        steps=[f"c^2 = ({num(a)})^2 + ({num(b)})^2 = {num(a * a + b * b)}", f"c = square root of {num(a * a + b * b)} = {sig(c)} m"],
        explanation=f"The line is the hypotenuse of a right triangle whose legs are the two sides, so it is about {sig(c)} m long.",
        fn="hypotenuse", inputs={"a": a, "b": b}, source=PRE, locator="Section 9.3, box 'The Pythagorean Theorem'")


def thermal_expansion(r):
    metal, alpha, other = r.choice([("copper", 17e-6, 12e-6), ("steel", 12e-6, 17e-6)])
    length, t1, t2 = r.choice([12, 18, 24, 30, 36, 45]), r.choice([20, 25, 28]), r.choice([55, 60, 65, 70])
    dt = t2 - t1
    d = alpha * length * dt * 1000
    a = f"{alpha:.6f}"
    return item(
        topic="arithmetic", subtopic="physics", difficulty="intermediate", tags=["thermal expansion", "hot water", metal], syllabus="Plumbing Arithmetic, D. Physics",
        text=f"A straight {metal} hot water line {length} m long is installed at {t1} degrees C and later carries water at {t2} degrees C. By how much does it lengthen? Use a coefficient of {a} per degree C.",
        answer=(d, f"{sig(d)} mm"),
        wrong=[(alpha * length * t2 * 1000, f"{sig(alpha * length * t2 * 1000)} mm", "This uses the final temperature. Expansion depends on the change in temperature."),
               (alpha * length * (t2 + t1) * 1000, f"{sig(alpha * length * (t2 + t1) * 1000)} mm", "This adds the two temperatures instead of subtracting them."),
               (d / 10, f"{sig(d / 10)} mm", "This is a decimal error when changing meters to millimeters."),
               (other * length * dt * 1000, f"{sig(other * length * dt * 1000)} mm", "This uses the coefficient of a different metal.")],
        given=[f"Length L = {length} m", f"Temperature change = {t2} - {t1} = {dt} degrees C", f"Coefficient = {a} per degree C"], assumptions=["The pipe is free to move", "The whole pipe reaches the water temperature"],
        formula="Change in length = coefficient x L x change in temperature",
        steps=[f"Change in temperature = {t2} - {t1} = {dt} degrees C", f"Change in length = {a} x {length} x {dt} = {d / 1000:.5f} m", f"Change in length = {sig(d)} mm"],
        explanation=f"The line grows about {sig(d)} mm. That movement needs an expansion loop, an offset or an expansion joint, or the pipe will strain its supports and joints.",
        fn="thermal_expansion_mm", inputs={"alpha": alpha, "L_m": length, "dT": dt}, source=CP2, locator="Section 13.2, Eq. 13.7 and Table 13.2 (linear thermal expansion)")


CONVERSIONS = [
    ("ft", "m", "length", 0.3048, NIST, "Appendix B.8, entry 'foot (ft)' to meter (m)", [12, 18, 35, 60, 75], "A pipe run measures {v} ft. What is this in meters?",
     [(1 / 0.3048, "This divides by 0.3048. A meter is longer than a foot, so the number must get smaller."), (3.048, "This is a decimal error: 1 ft is 0.3048 m, not 3.048 m."), (0.9144, "This is the factor for yards.")]),
    ("in", "mm", "length", 25.4, NIST, "Appendix B.8, entry 'inch (in)' to meter (m)", [1.5, 2, 2.5, 3, 4, 6], "What is a length of {v} in expressed in millimeters?",
     [(2.54, "This is the answer in centimeters."), (30.48, "This mixes in the foot-to-centimeter factor."), (20, "This uses a rough 20 mm per inch.")]),
    ("gal", "L", "volume", 3.785412, NIST, "Appendix B.8, entry 'gallon (U.S.)' to liter (L)", [30, 50, 80, 120, 250, 500], "A tank holds {v} U.S. gallons. What is its capacity in liters?",
     [(4.54609, "This uses the imperial gallon, which is larger than the U.S. gallon."), (1 / 3.785412, "This divides instead of multiplying."), (3, "This uses a rough 3 L per gallon.")]),
    ("psi", "kPa", "pressure", 6.895, UP1, "Section 14.2, Table 14.3 (1 psi = 6.895 x 10^3 Pa)", [20, 40, 60, 80, 125], "A pressure gauge reads {v} psi. What is this in kilopascals?",
     [(1 / 6.895, "This divides instead of multiplying."), (14.7, "This uses 14.7, the atmospheric pressure in psi, which is not a conversion factor."), (9.81, "This uses the factor for meters of water.")]),
    ("gpm", "L/s", "flow", 3.785412 / 60, NIST, "Appendix B.8, entry 'gallon (U.S.)' to liter (L); 1 min = 60 s", [15, 25, 40, 60, 100], "A pump delivers {v} U.S. gallons per minute. What is the flow in liters per second?",
     [(3.785412, "This is the flow in liters per minute. Divide by 60 for liters per second."), (4.54609 / 60, "This uses the imperial gallon."), (1 / 60, "This changes minutes to seconds but leaves gallons as gallons.")]),
    ("ft of water", "kPa", "pressure", 2.989067, NIST, "Appendix B.8, entry 'foot of water, conventional (ftH2O)' to pascal (Pa)", [20, 35, 50, 80], "A pump adds a head of {v} ft of water. What pressure is this in kilopascals?",
     [(9.80665, "This treats the feet as meters."), (0.3048, "This is the head in meters of water, not the pressure."), (6.895, "This uses the factor for psi.")]),
]


def unit_conversion(r):
    unit, to, kind, f, src, loc, values, ask, bad = r.choice(CONVERSIONS)
    v = r.choice(values)
    ans = v * f
    fs = num(round(f, 6))
    return item(
        topic="arithmetic", subtopic="unit_conversion", difficulty="basic", tags=["conversion", kind, unit], syllabus="Plumbing Arithmetic, D. Physics",
        text=ask.format(v=num(v)), answer=(ans, f"{sig(ans)} {to}"),
        wrong=[(v * k, f"{sig(v * k)} {to}", note) for k, note in bad],
        given=[f"{num(v)} {unit}", f"1 {unit} = {fs} {to}"], assumptions=[],
        formula=f"{to} = {unit} x {fs}",
        steps=[f"{num(v)} x {fs} = {sig(ans, 4)} {to}", f"Rounded: {sig(ans)} {to}"],
        explanation=f"Multiply by {fs}, the number of {to} in 1 {unit}: {num(v)} {unit} is about {sig(ans)} {to}.",
        fn="convert", inputs={"value": v, "factor": round(f, 6)}, source=src, locator=loc)


def column_pressure(r):
    h = r.choice([4, 6, 8, 10, 12, 18, 20, 25])
    p = RHO * G * h / 1000
    return item(
        topic="arithmetic", subtopic="pressure", difficulty="basic", tags=["hydrostatic pressure", "head"], syllabus="Plumbing Arithmetic, D. Physics",
        text=f"A vertical pipe is filled with water to a height of {h} m. What is the gauge pressure at the bottom?",
        answer=(p, f"{sig(p)} kPa"),
        wrong=[(h, f"{sig(h)} kPa", "This is the height in meters. Multiply it by 9.81 to get kilopascals."),
               (h * 6.895, f"{sig(h * 6.895)} kPa", "This uses the psi-to-kPa factor on a height."),
               (p + 101.325, f"{sig(p + 101.325)} kPa", "This adds atmospheric pressure. A gauge pressure does not include it."),
               (p / 10, f"{sig(p / 10)} kPa", "This is a decimal error.")],
        given=[f"Height h = {h} m", WATER], assumptions=["The water is at rest", "The top is open to the air"],
        formula="p = density x g x h",
        steps=[f"p = 1,000 x 9.81 x {h} = {num(RHO * G * h)} Pa", f"p = {sig(p)} kPa"],
        explanation=f"Every meter of water adds 9.81 kPa, so {h} m gives about {sig(p)} kPa whatever the pipe diameter.",
        fn="hydrostatic_kPa", inputs={"h_m": h, "rho": RHO, "g": G}, source=UP1, locator=DEPTH)


def flow_from_velocity(r):
    d, v = r.choice([25, 32, 40, 65, 75, 100, 150]), r.choice([0.8, 1.0, 1.2, 1.8, 2.0, 2.4])
    dm = d / 1000
    q = math.pi / 4 * dm ** 2 * v * 1000
    return item(
        topic="arithmetic", subtopic="flow", difficulty="intermediate", tags=["flow rate", "velocity", "pipe area"], syllabus="Plumbing Arithmetic, D. Physics",
        text=f"Water runs full in a pipe with an inside diameter of {d} mm at {num(v)} m/s. What is the flow rate?",
        answer=(q, f"{sig(q)} L/s"),
        wrong=[(q * 4, f"{sig(q * 4)} L/s", "This uses the diameter as the radius."),
               (dm ** 2 * v * 1000, f"{sig(dm ** 2 * v * 1000)} L/s", "This leaves out pi/4 and treats the pipe as square."),
               (q / 10, f"{sig(q / 10)} L/s", "This is a decimal error when changing cubic meters to liters."),
               (q * 2, f"{sig(q * 2)} L/s", "This is twice the flow: the area is pi x d^2 / 4, not / 2.")],
        given=[f"Inside diameter = {d} mm = {num(dm)} m", f"Velocity v = {num(v)} m/s"], assumptions=["The pipe runs full", "Average velocity"],
        formula="Q = A x v = (pi x d^2 / 4) x v",
        steps=[f"A = pi x ({num(dm)})^2 / 4 = {math.pi / 4 * dm ** 2:.6f} m^2", f"Q = {math.pi / 4 * dm ** 2:.6f} x {num(v)} = {q / 1000:.6f} m^3/s", f"Q = {sig(q)} L/s"],
        explanation=f"Flow is area times velocity. The pipe carries about {sig(q)} L/s, or {sig(q * 60)} L/min.",
        fn="pipe_flow_Ls", inputs={"d_m": dm, "v_ms": v}, source=UP1, locator="Section 14.5 (flow rate Q = A v)")


def velocity_from_flow(r):
    d, q = r.choice([32, 40, 50, 65, 75, 100]), r.choice([1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 8.0])
    dm = d / 1000
    area = math.pi / 4 * dm ** 2
    v = q / 1000 / area
    if not 0.5 <= v <= 3.0:
        raise Unsuitable
    return item(
        topic="arithmetic", subtopic="flow", difficulty="intermediate", tags=["velocity", "flow rate", "pipe area"], syllabus="Plumbing Arithmetic, D. Physics",
        text=f"A pipe with an inside diameter of {d} mm carries {num(q)} L/s of water and runs full. What is the average velocity?",
        answer=(v, f"{sig(v)} m/s"),
        wrong=[(v / 4, f"{sig(v / 4)} m/s", "This uses the diameter as the radius, which makes the area four times too large."),
               (q / 1000 / dm ** 2, f"{sig(q / 1000 / dm ** 2)} m/s", "This leaves out pi/4 and treats the pipe as square."),
               (v * 2, f"{sig(v * 2)} m/s", "This is twice the velocity: the area is pi x d^2 / 4."),
               (v * 1.5, f"{sig(v * 1.5)} m/s", "This does not follow from Q = A x v: check the area.")],
        given=[f"Inside diameter = {d} mm = {num(dm)} m", f"Flow Q = {num(q)} L/s = {num(q / 1000)} m^3/s"], assumptions=["The pipe runs full"],
        formula="v = Q / A, with A = pi x d^2 / 4",
        steps=[f"A = pi x ({num(dm)})^2 / 4 = {area:.6f} m^2", f"v = {num(q / 1000)} / {area:.6f} = {sig(v)} m/s"],
        explanation=f"Change liters per second to cubic meters per second, then divide by the pipe area. The water moves at about {sig(v)} m/s.",
        fn="pipe_velocity_ms", inputs={"Q_Ls": q, "d_m": dm}, source=UP1, locator="Section 14.5 (flow rate Q = A v)")


def reducer_velocity(r):
    d1, d2 = r.choice([(75, 50), (100, 75), (100, 50), (65, 40), (150, 100), (40, 25), (32, 20)])
    v1 = r.choice([0.6, 0.8, 0.9, 1.0, 1.1])
    v2 = v1 * (d1 / d2) ** 2
    return item(
        topic="arithmetic", subtopic="flow", difficulty="intermediate", tags=["continuity", "reducer", "velocity"], syllabus="Plumbing Arithmetic, D. Physics",
        text=f"Water moves at {num(v1)} m/s in a {d1} mm pipe and then passes a reducer into a {d2} mm pipe. What is the velocity in the smaller pipe?",
        answer=(v2, f"{sig(v2)} m/s"),
        wrong=[(v1 * d1 / d2, f"{sig(v1 * d1 / d2)} m/s", "This uses the ratio of the diameters. The areas depend on the diameters squared."),
               (v1 * (d2 / d1) ** 2, f"{sig(v1 * (d2 / d1) ** 2)} m/s", "This turns the ratio upside down. Water speeds up in the smaller pipe."),
               (v1, f"{sig(v1)} m/s", "The flow stays the same, not the velocity."),
               (v2 * 1.5, f"{sig(v2 * 1.5)} m/s", "This is too fast: square the diameter ratio once only.")],
        given=[f"d1 = {d1} mm, v1 = {num(v1)} m/s", f"d2 = {d2} mm"], assumptions=["Both pipes run full", "Inside diameters"],
        formula="A1 x v1 = A2 x v2, so v2 = v1 x (d1 / d2)^2",
        steps=[f"d1 / d2 = {d1} / {d2} = {num(round(d1 / d2, 4))}", f"v2 = {num(v1)} x ({num(round(d1 / d2, 4))})^2", f"v2 = {sig(v2)} m/s"],
        explanation=f"The same flow must pass both pipes, so the velocity rises as the area falls, to about {sig(v2)} m/s.",
        fn="continuity_v2", inputs={"v1_ms": v1, "d1": d1, "d2": d2}, source=UP1, locator="Section 14.5, Eq. 14.14 (continuity)")


# ---------------------------------------------------------------- Sanitation, Plumbing Design and Installation

def static_pressure(r):
    top, z = r.choice([15, 18, 20, 24, 28, 30]), r.choice([1.2, 3, 4.5, 6, 7.5, 9])
    h = top - z
    p = RHO * G * h / 1000
    return item(
        topic="design_installation", subtopic="water_distribution", difficulty="intermediate", tags=["elevated tank", "static pressure", "fixture"], syllabus="Design and Installation, C. Water supply and distribution system",
        text=f"The water level in an elevated tank is {top} m above the ground. A faucet is {num(z)} m above the ground. With no water flowing, what is the gauge pressure at the faucet?",
        answer=(p, f"{sig(p)} kPa"),
        wrong=[(RHO * G * top / 1000, f"{sig(RHO * G * top / 1000)} kPa", "This uses the full height of the tank and ignores the height of the faucet."),
               (RHO * G * z / 1000, f"{sig(RHO * G * z / 1000)} kPa", "This uses the height of the faucet above the ground, not the water above the faucet."),
               (RHO * G * (top + z) / 1000, f"{sig(RHO * G * (top + z) / 1000)} kPa", "This adds the two heights. Only the water above the faucet counts."),
               (h, f"{sig(h)} kPa", "This is the head in meters. Multiply by 9.81 for kilopascals.")],
        given=[f"Water level = {top} m above ground", f"Faucet = {num(z)} m above ground", WATER], assumptions=["No flow, so no friction loss"],
        formula="p = density x g x (water level - faucet height)",
        steps=[f"Head above the faucet = {top} - {num(z)} = {num(h)} m", f"p = 1,000 x 9.81 x {num(h)} = {num(RHO * G * h)} Pa", f"p = {sig(p)} kPa"],
        explanation=f"Only the {num(h)} m of water above the faucet makes pressure there, about {sig(p)} kPa. When water flows, friction makes it lower.",
        fn="static_pressure_kPa", inputs={"level_m": top, "outlet_m": z, "rho": RHO, "g": G}, source=UP1, locator=DEPTH)


def base_pressure(r):
    h, need, loss = r.choice([6, 9, 12, 15, 18, 21]), r.choice([55, 70, 80, 100, 110]), r.choice([20, 25, 30, 40, 45])
    lift = RHO * G * h / 1000
    p = need + lift + loss
    return item(
        topic="design_installation", subtopic="water_distribution", difficulty="advanced", tags=["pressure", "riser", "friction loss"], syllabus="Design and Installation, C. Water supply and distribution system",
        text=f"The highest fixture is {h} m above the pressure gauge at the base of a building riser. The fixture needs {need} kPa while flowing, and friction takes {loss} kPa. What is the least pressure needed at the base?",
        answer=(p, f"{sig(p)} kPa"),
        wrong=[(lift + need, f"{sig(lift + need)} kPa", "This leaves out the friction loss."),
               (lift + loss, f"{sig(lift + loss)} kPa", "This leaves out the pressure the fixture itself needs."),
               (need + loss, f"{sig(need + loss)} kPa", "This leaves out the pressure needed to lift the water."),
               (need + lift - loss, f"{sig(need + lift - loss)} kPa", "This subtracts the friction loss. The base must supply it.")],
        given=[f"Height = {h} m", f"Pressure needed at the fixture = {need} kPa", f"Friction loss = {loss} kPa", WATER], assumptions=["The fixture pressure and friction loss are as given; they are not code values"],
        formula="p(base) = p(fixture) + density x g x h + friction loss",
        steps=[f"Lift = 1,000 x 9.81 x {h} = {num(RHO * G * h)} Pa = {num(lift)} kPa", f"p = {need} + {num(lift)} + {loss}", f"p = {sig(p, 4)} kPa, or about {sig(p)} kPa"],
        explanation=f"The base must cover three things: the lift, the friction and the pressure left at the fixture. Together they need about {sig(p)} kPa. If the street main gives less, a booster pump or elevated tank is needed.",
        fn="base_pressure_kPa", inputs={"need_kPa": need, "loss_kPa": loss, "h_m": h, "rho": RHO, "g": G}, source=UP1, locator=DEPTH)


def storage_demand(r):
    n, q, days = r.choice([12, 20, 25, 30, 40, 60, 80]), r.choice([100, 120, 135, 150, 180]), r.choice([2, 3])
    v = n * q * days / 1000
    return item(
        topic="design_installation", subtopic="water_distribution", difficulty="basic", tags=["storage tank", "water demand"], syllabus="Design and Installation, H. Water pump, tank, cistern",
        text=f"A building has {n} occupants who each use {q} L of water a day. What storage volume holds a reserve for {days} days?",
        answer=(v, f"{sig(v)} m^3"),
        wrong=[(n * q / 1000, f"{sig(n * q / 1000)} m^3", "This is the use for one day only."),
               (n * q / days / 1000, f"{sig(n * q / days / 1000)} m^3", "This divides by the number of days instead of multiplying."),
               (v * 10, f"{sig(v * 10)} m^3", "This is a decimal error: 1 m^3 is 1,000 L."),
               (v * 1.5, f"{sig(v * 1.5)} m^3", "This is more than the reserve asked for.")],
        given=[f"Occupants = {n}", f"Use = {q} L per person per day", f"Reserve = {days} days"], assumptions=["The daily use is as given; it is not a code value", "No fire reserve or freeboard"],
        formula="V = occupants x daily use x days",
        steps=[f"Daily use = {n} x {q} = {num(n * q)} L", f"For {days} days: {num(n * q)} x {days} = {num(n * q * days)} L", f"V = {num(n * q * days)} / 1,000 = {sig(v)} m^3"],
        explanation=f"Find the use for one day, multiply by the days, then change liters to cubic meters: about {sig(v)} m^3.",
        fn="tank_demand_m3", inputs={"persons": n, "lpcd": q, "days": days}, source=UP1, locator=FLOWQ)


def septic_length(r):
    v, w, d = r.choice([3, 3.6, 4.5, 5, 6, 7.5, 9]), r.choice([1.0, 1.2, 1.5, 1.8]), r.choice([1.2, 1.5, 1.8])
    length = v / (w * d)
    if not 1.5 <= length <= 5 or length < w:
        raise Unsuitable
    return item(
        topic="design_installation", subtopic="sewage_disposal", difficulty="intermediate", tags=["septic tank", "volume", "sizing"], syllabus="Design and Installation, B. Waste water treatment and disposal",
        text=f"A septic tank must hold {num(v)} m^3 of liquid. Its inside width is {num(w)} m and its liquid depth is {num(d)} m. What inside length is needed?",
        answer=(length, f"{sig(length)} m"),
        wrong=[(v / (w + d), f"{sig(v / (w + d))} m", "This divides by the width plus the depth. The cross-section is width times depth."),
               (v / w, f"{sig(v / w)} m", "This forgets the liquid depth."),
               (v / d, f"{sig(v / d)} m", "This forgets the width."),
               (length / 2, f"{sig(length / 2)} m", "This is half the length needed.")],
        given=[f"Liquid volume = {num(v)} m^3", f"Inside width = {num(w)} m", f"Liquid depth = {num(d)} m"], assumptions=["The required volume is given; the code minimum is a separate check", "The space above the liquid is not counted"],
        formula="V = L x W x D, so L = V / (W x D)",
        steps=[f"Cross-section = {num(w)} x {num(d)} = {num(w * d)} m^2", f"L = {num(v)} / {num(w * d)} = {sig(length)} m"],
        explanation=f"Divide the liquid volume by the area across the tank. The inside length is about {sig(length)} m. Wall thickness and the air space on top are extra.",
        fn="box_length_m", inputs={"V_m3": v, "W_m": w, "D_m": d}, source=PRE, locator=VOL + ", V = LWH")


def invert_elevation(r):
    up, run, s = r.choice([2.4, 2.85, 3.2, 3.6, 4.5]), r.choice([9, 12, 15, 18, 24, 30]), r.choice([1, 1.5, 2])
    fall = run * s / 100
    down = up - fall
    return item(
        topic="design_installation", subtopic="drainage_and_sewers", difficulty="intermediate", tags=["invert elevation", "slope", "house sewer"], syllabus="Design and Installation, D. Sanitary drainage and ventilating system",
        text=f"A house sewer starts at an invert elevation of {up:.2f} m. It runs {run} m at a uniform slope of {num(s)}%. What is the invert elevation at the lower end?",
        answer=(down, f"{down:.3f} m"),
        wrong=[(up + fall, f"{up + fall:.3f} m", "This adds the fall. A drain goes down in the direction of flow."),
               (fall, f"{fall:.3f} m", "This is the fall only, not the elevation."),
               (up - fall / 10, f"{up - fall / 10:.3f} m", "This is a decimal error in the percent slope."),
               (up - 2 * fall, f"{up - 2 * fall:.3f} m", "This takes the fall off twice.")],
        given=[f"Upper invert = {up:.2f} m", f"Length = {run} m", f"Slope = {num(s)}%"], assumptions=["Uniform slope", "Length measured horizontally"],
        formula="Lower invert = upper invert - (slope x length)",
        steps=[f"Fall = {num(s)}/100 x {run} = {num(fall)} m", f"Lower invert = {up:.2f} - {num(fall)} = {down:.3f} m"],
        explanation=f"The sewer falls {num(fall)} m along its length, so the lower invert is at {down:.3f} m. Compare it with the connection point before digging.",
        fn="invert_down_m", inputs={"up_m": up, "run_m": run, "slope_pct": s}, source=PRE, locator="Section 6.1 (percent as a ratio with denominator 100)")


def roof_runoff(r):
    a, i = r.choice([80, 120, 150, 180, 200, 250, 300, 400]), r.choice([60, 75, 90, 100, 120, 150])
    q = a * i / 3600
    return item(
        topic="design_installation", subtopic="storm_drainage", difficulty="advanced", tags=["storm drainage", "roof drain", "rainfall"], syllabus="Design and Installation, E. Storm and sub-surface drainage system",
        text=f"A roof with a horizontal area of {a} m^2 receives rain at {i} mm per hour. If all of it runs off, what flow must the downspouts carry?",
        answer=(q, f"{sig(q)} L/s"),
        wrong=[(a * i / 1000, f"{sig(a * i / 1000)} L/s", "This is the runoff in cubic meters per hour, not liters per second."),
               (a * i / 60 / 10, f"{sig(a * i / 600)} L/s", "This changes the hour to seconds wrongly. One hour is 3,600 s."),
               (q / 2, f"{sig(q / 2)} L/s", "This is half of the runoff. The question says all of the rain runs off."),
               (q * 2, f"{sig(q * 2)} L/s", "This counts the roof area twice.")],
        given=[f"Roof area = {a} m^2 (horizontal)", f"Rainfall = {i} mm per hour"], assumptions=["All the rain runs off", "The rainfall rate is as given; it is not a code value", "1 mm of rain on 1 m^2 is 1 L"],
        formula="Q = area x rainfall depth / time",
        steps=[f"In one hour: {a} x {i} = {num(a * i)} L", f"Q = {num(a * i)} / 3,600 s", f"Q = {sig(q)} L/s"],
        explanation=f"One millimeter of rain on one square meter is one liter. The roof sheds {num(a * i)} L in an hour, which is about {sig(q)} L/s to share among the downspouts.",
        fn="roof_runoff_Ls", inputs={"area_m2": a, "rain_mm_h": i}, source=UP1, locator=FLOWQ)


def water_heat(r):
    v, t1, t2 = r.choice([80, 100, 120, 150, 200, 300]), r.choice([25, 27, 28]), r.choice([50, 55, 60, 65])
    dt = t2 - t1
    q = v * 4186 * dt / 1e6
    return item(
        topic="design_installation", subtopic="water_heating", difficulty="intermediate", tags=["water heater", "heat", "specific heat"], syllabus="Design and Installation, F. Water heating system",
        text=f"How much heat raises {v} L of water from {t1} to {t2} degrees C? Take 1 L as 1 kg and the specific heat of water as 4,186 J per kg per degree C.",
        answer=(q, f"{sig(q)} MJ"),
        wrong=[(v * 4186 * t2 / 1e6, f"{sig(v * 4186 * t2 / 1e6)} MJ", "This uses the final temperature. Heat depends on the change in temperature."),
               (v * dt / 1000, f"{sig(v * dt / 1000)} MJ", "This leaves out the specific heat; it is the heat in thousands of kilocalories."),
               (v * 4186 * (t1 + t2) / 1e6, f"{sig(v * 4186 * (t1 + t2) / 1e6)} MJ", "This adds the temperatures instead of subtracting them."),
               (q / 2, f"{sig(q / 2)} MJ", "This is half of the heat needed.")],
        given=[f"Mass = {v} kg", f"Temperature rise = {t2} - {t1} = {dt} degrees C", "c = 4,186 J per kg per degree C"], assumptions=["No heat is lost from the tank"],
        formula="Q = m x c x change in temperature",
        steps=[f"Change in temperature = {t2} - {t1} = {dt} degrees C", f"Q = {v} x 4,186 x {dt} = {num(v * 4186 * dt)} J", f"Q = {sig(q)} MJ"],
        explanation=f"Heat is mass times specific heat times temperature rise, about {sig(q)} MJ. A real heater needs more, because some heat is lost.",
        fn="heat_MJ", inputs={"m_kg": v, "c": 4186, "dT": dt}, source=CP2, locator="Section 14.2, Eq. 14.2 and Table 14.1 (Q = m c x change in temperature)")


def heating_time(r):
    v, t1, t2, p = r.choice([50, 80, 100, 120, 150, 200]), r.choice([25, 27, 28]), r.choice([50, 55, 60]), r.choice([1.5, 2, 3, 4.5, 6])
    dt = t2 - t1
    joules = v * 4186 * dt
    t = joules / (p * 1000) / 3600
    if not 0.4 <= t <= 6:
        raise Unsuitable
    return item(
        topic="design_installation", subtopic="water_heating", difficulty="advanced", tags=["water heater", "heating time", "power"], syllabus="Design and Installation, F. Water heating system",
        text=f"A {num(p)} kW electric heater warms {v} L of water from {t1} to {t2} degrees C. Ignoring heat loss, how long does it take? Use 4,186 J per kg per degree C.",
        answer=(t, f"{sig(t)} h"),
        wrong=[(t * t2 / dt, f"{sig(t * t2 / dt)} h", "This uses the final temperature instead of the temperature rise."),
               (t * p, f"{sig(t * p)} h", "This forgets to divide by the heater power."),
               (t / 4.186, f"{sig(t / 4.186)} h", "This leaves out the specific heat of water."),
               (t * 2, f"{sig(t * 2)} h", "This is twice the time needed.")],
        given=[f"Mass = {v} kg", f"Temperature rise = {dt} degrees C", f"Power = {num(p)} kW = {num(p * 1000)} J/s"], assumptions=["1 L of water is 1 kg", "All the electric power goes into the water"],
        formula="time = m x c x change in temperature / power",
        steps=[f"Heat = {v} x 4,186 x {dt} = {num(joules)} J", f"Time = {num(joules)} / {num(p * 1000)} = {num(round(joules / (p * 1000)))} s", f"Time = {sig(t)} h"],
        explanation=f"Find the heat needed, then divide by the heat supplied each second. It takes about {sig(t)} h; losses make the real time a little longer.",
        fn="heat_time_h", inputs={"m_kg": v, "c": 4186, "dT": dt, "P_kW": p}, source=CP2, locator="Section 14.2, Eq. 14.2 (Q = m c x change in temperature)")


# ---------------------------------------------------------------- Practical Problems

def pump_power(r):
    q, h, eff = r.choice([2, 3, 4, 5, 6, 8, 10]), r.choice([15, 18, 20, 24, 30, 35]), r.choice([60, 65, 70, 75])
    water = RHO * G * q * h / 1e6
    p = water / (eff / 100)
    return item(
        topic="practical", subtopic="pumps", difficulty="advanced", tags=["pump", "power", "head", "efficiency"], syllabus="Design and Installation, H. Water pump, tank, cistern",
        text=f"A pump lifts {q} L/s of water against a total head of {h} m. Its efficiency is {eff}%. What power must the motor deliver to the pump?",
        answer=(p, f"{sig(p)} kW"),
        wrong=[(water, f"{sig(water)} kW", "This is the power given to the water. The pump needs more because of its losses."),
               (water * eff / 100, f"{sig(water * eff / 100)} kW", "This multiplies by the efficiency. The input must be larger than the output."),
               (q * h / 1000 / (eff / 100), f"{sig(q * h / 1000 / (eff / 100))} kW", "This leaves out g = 9.81 m/s^2."),
               (p * 2, f"{sig(p * 2)} kW", "This is twice the power needed.")],
        given=[f"Flow Q = {q} L/s = {num(q / 1000)} m^3/s", f"Total head H = {h} m", f"Efficiency = {num(eff / 100)}", WATER], assumptions=["The head already includes friction losses"],
        formula="P = density x g x Q x H / efficiency",
        steps=[f"Water power = 1,000 x 9.81 x {num(q / 1000)} x {h} = {num(round(water * 1000, 1))} W", f"P = {num(round(water, 5))} / {num(eff / 100)}", f"P = {sig(p)} kW"],
        explanation=f"The water receives {sig(water)} kW. Dividing by the efficiency gives about {sig(p)} kW at the pump shaft; choose the next larger standard motor.",
        fn="pump_power_kW", inputs={"Q_Ls": q, "H_m": h, "eff": eff / 100, "rho": RHO, "g": G}, source=CP2, locator="Section 12.3, Eq. 12.39 and 12.40 (power in fluid flow); Section 7.6, Eq. 7.68 (efficiency)")


def two_pipes(r):
    v, q1, q2 = r.choice([3000, 4500, 5400, 6000, 7200, 9000, 10800]), r.choice([0.3, 0.4, 0.5, 0.6]), r.choice([0.2, 0.25, 0.8, 1.0])
    t = v / (q1 + q2) / 3600
    return item(
        topic="practical", subtopic="storage_and_supply", difficulty="intermediate", tags=["filling time", "flow rate", "tank"], syllabus="Practical Problems, E. Maintenance and repair; Design, H. Tanks",
        text=f"Two lines fill an empty {num(v)} L tank together. One gives {num(q1)} L/s and the other {num(q2)} L/s. How long do they take?",
        answer=(t, f"{sig(t)} h"),
        wrong=[(v / q1 / 3600, f"{sig(v / q1 / 3600)} h", "This is the time with the first line alone."),
               (v / q2 / 3600, f"{sig(v / q2 / 3600)} h", "This is the time with the second line alone."),
               (2 * t, f"{sig(2 * t)} h", "This uses the average of the two flows. Together the flows add."),
               ((v / q1 + v / q2) / 3600, f"{sig((v / q1 + v / q2) / 3600)} h", "This adds the two separate times. Two lines together must be faster than either one.")],
        given=[f"Volume = {num(v)} L", f"Flows = {num(q1)} L/s and {num(q2)} L/s"], assumptions=["Both flows stay steady", "Nothing is drawn from the tank"],
        formula="time = volume / (Q1 + Q2)",
        steps=[f"Total flow = {num(q1)} + {num(q2)} = {num(q1 + q2)} L/s", f"Time = {num(v)} / {num(q1 + q2)} = {num(round(v / (q1 + q2)))} s", f"Time = {sig(t)} h"],
        explanation=f"Add the flows, not the times. Together the lines fill the tank in about {sig(t)} h.",
        fn="fill_time_two_h", inputs={"V_L": v, "Q1_Ls": q1, "Q2_Ls": q2}, source=UP1, locator=FLOWQ)


def fill_time(r):
    v, q = r.choice([1200, 1800, 2700, 4500, 5000, 7200, 9000]), r.choice([0.25, 0.4, 0.6, 0.75, 1.2])
    t = v / q / 3600
    return item(
        topic="practical", subtopic="storage_and_supply", difficulty="basic", tags=["filling time", "flow rate", "tank"], syllabus="Design and Installation, H. Water pump, tank, cistern",
        text=f"A supply line delivers a steady {num(q)} L/s into an empty {num(v)} L tank. How long does the tank take to fill?",
        answer=(t, f"{sig(t)} h"),
        wrong=[(v * q / 3600, f"{sig(v * q / 3600)} h", "This multiplies by the flow instead of dividing."),
               (v / q / 60 / 100, f"{sig(v / q / 6000)} h", "This changes seconds to hours wrongly. One hour is 3,600 s."),
               (t * 2, f"{sig(t * 2)} h", "This is twice the filling time."),
               (t / 2, f"{sig(t / 2)} h", "This is half the filling time.")],
        given=[f"Volume = {num(v)} L", f"Flow = {num(q)} L/s"], assumptions=["The flow stays steady", "Nothing is drawn from the tank"],
        formula="time = volume / flow",
        steps=[f"Time = {num(v)} / {num(q)} = {num(round(v / q))} s", f"Time = {num(round(v / q))} / 3,600 = {sig(t)} h"],
        explanation=f"Divide the volume by the flow to get seconds, then by 3,600 to get hours: about {sig(t)} h.",
        fn="fill_time_h", inputs={"V_L": v, "Q_Ls": q}, source=UP1, locator=FLOWQ)


def leak_loss(r):
    q, days = r.choice([0.05, 0.08, 0.1, 0.15, 0.2, 0.25, 0.4]), r.choice([7, 15, 30])
    v = q * 60 * 24 * days / 1000
    return item(
        topic="practical", subtopic="troubleshooting", difficulty="intermediate", tags=["leak", "water loss", "maintenance"], syllabus="Practical Problems, E. Maintenance and repair",
        text=f"A leaking faucet loses {num(q)} L of water every minute. How much water is lost in {days} days?",
        answer=(v, f"{sig(v)} m^3"),
        wrong=[(v / 60, f"{sig(v / 60)} m^3", "This treats the loss as liters per hour. There are 60 minutes in an hour."),
               (v / days, f"{sig(v / days)} m^3", "This is the loss for one day only."),
               (v / 2, f"{sig(v / 2)} m^3", "This counts only 12 hours a day."),
               (v * 10, f"{sig(v * 10)} m^3", "This is a decimal error: 1 m^3 is 1,000 L.")],
        given=[f"Leak = {num(q)} L per minute", f"Time = {days} days"], assumptions=["The leak runs day and night at a steady rate"],
        formula="V = leak rate x time",
        steps=[f"Minutes = {days} x 24 x 60 = {num(days * 1440)}", f"V = {num(q)} x {num(days * 1440)} = {num(q * days * 1440)} L", f"V = {sig(v)} m^3"],
        explanation=f"A small leak never stops, so it adds up: about {sig(v)} m^3 in {days} days. The water meter shows it even when every fixture is shut.",
        fn="leak_volume_m3", inputs={"rate_L_min": q, "days": days}, source=UP1, locator=FLOWQ)


def pipe_lengths(r):
    total, waste, stock = r.choice([58, 74, 95, 110, 130, 165, 190, 220]), r.choice([5, 8, 10]), r.choice([3, 6])
    need = total * (1 + waste / 100)
    n = math.ceil(round(need / stock, 9))
    plain, down = math.ceil(total / stock), math.floor(need / stock)
    if need / stock == down:
        raise Unsuitable
    return item(
        topic="practical", subtopic="estimates", difficulty="intermediate", tags=["bill of materials", "waste allowance", "pipe lengths"], syllabus="Practical Problems, F. Bill of materials and estimates",
        text=f"A job needs {total} m of pipe, plus {waste}% for waste. Pipe is sold in {stock} m lengths. How many lengths must be ordered?",
        answer=(n, f"{n} lengths"),
        wrong=[(plain, f"{plain} lengths", "This leaves out the waste allowance."),
               (down, f"{down} lengths", "This rounds down, so the job would run short."),
               (math.ceil(total * (1 + 2 * waste / 100) / stock), f"{math.ceil(total * (1 + 2 * waste / 100) / stock)} lengths", "This adds the waste allowance twice."),
               (n + 5, f"{n + 5} lengths", "This orders more than the job and its waste allowance need."),
               (max(n - 6, 1), f"{max(n - 6, 1)} lengths", "This is not enough pipe even without waste.")],
        given=[f"Pipe needed = {total} m", f"Waste = {waste}%", f"Stock length = {stock} m"], assumptions=["Only whole lengths can be bought", "The waste allowance is as given"],
        formula="Lengths = needed length x (1 + waste) / stock length, rounded up",
        steps=[f"With waste: {total} x {num(1 + waste / 100)} = {num(need)} m", f"{num(need)} / {stock} = {num(round(need / stock, 2))}", f"Round up to {n} lengths"],
        explanation=f"Add the waste first, then divide and always round up, because part of a length cannot be bought: {n} lengths.",
        fn="pipe_lengths", inputs={"total_m": total, "waste_pct": waste, "stock_m": stock}, source=PRE, locator="Section 6.2 (applications of percent; percent increase)")


def job_estimate(r):
    m, lab, cont = r.choice([45000, 60000, 85000, 120000, 160000]), r.choice([35, 40, 45]), r.choice([5, 10])
    base = m * (1 + lab / 100)
    total = base * (1 + cont / 100)
    return item(
        topic="practical", subtopic="estimates", difficulty="intermediate", tags=["cost estimate", "labor", "contingency"], syllabus="Practical Problems, F. Bill of materials and estimates",
        text=f"Materials for a plumbing job cost {peso(m)}. Labor is estimated at {lab}% of materials, and a contingency of {cont}% is added to materials plus labor. What is the total estimate?",
        answer=(total, peso(total)),
        wrong=[(base, peso(base), "This leaves out the contingency."),
               (m * (1 + cont / 100), peso(m * (1 + cont / 100)), "This leaves out the labor."),
               (m * (lab + cont) / 100, peso(m * (lab + cont) / 100), "This is only the added amounts. The materials themselves are missing."),
               (base * (1 + 2 * cont / 100), peso(base * (1 + 2 * cont / 100)), "This adds the contingency twice.")],
        given=[f"Materials = {peso(m)}", f"Labor = {lab}% of materials", f"Contingency = {cont}% of materials plus labor"], assumptions=["The percentages are as given for this job", "Taxes and profit are not included"],
        formula="Total = materials x (1 + labor share) x (1 + contingency)",
        steps=[f"Labor = {num(lab / 100)} x {num(m)} = {peso(m * lab / 100)}", f"Materials + labor = {peso(base)}", f"Contingency = {num(cont / 100)} x {num(base)} = {peso(base * cont / 100)}", f"Total = {peso(total)}"],
        explanation=f"Work in order: labor on the materials, then contingency on both together. The estimate is {peso(total)}.",
        fn="job_estimate", inputs={"materials": m, "labor_pct": lab, "contingency_pct": cont}, source=PRE, locator="Section 6.2 (applications of percent; percent increase)")


def head_from_gauge(r):
    p = r.choice([120, 150, 180, 200, 250, 350, 400])
    h = p * 1000 / (RHO * G)
    return item(
        topic="practical", subtopic="pressure_and_head", difficulty="basic", tags=["pressure", "head", "gauge"], syllabus="Plumbing Arithmetic, D. Physics",
        text=f"With all fixtures shut, a gauge at the ground floor reads {p} kPa. How high above the gauge can this pressure hold water?",
        answer=(h, f"{sig(h)} m"),
        wrong=[(p / 6.895, f"{sig(p / 6.895)} m", "This gives the pressure in psi, not the height in meters."),
               (p / 9.81 * 0.3048, f"{sig(p / 9.81 * 0.3048)} m", "This applies the foot-to-meter factor to a value already in meters."),
               (p / 9.81 / 0.3048, f"{sig(p / 9.81 / 0.3048)} m", "This is the height in feet."),
               (p / 100, f"{sig(p / 100)} m", "This is the pressure in bars. One bar holds about 10.2 m of water.")],
        given=[f"Gauge pressure p = {p} kPa", WATER], assumptions=["No flow, so no friction loss"],
        formula="h = p / (density x g)",
        steps=[f"h = {num(p * 1000)} / (1,000 x 9.81)", f"h = {sig(h, 4)} m, or about {sig(h)} m"],
        explanation=f"Each 9.81 kPa holds up 1 m of water, so {p} kPa reaches about {sig(h)} m. Fixtures near that height would have almost no pressure left.",
        fn="pressure_head_m", inputs={"p_kPa": p, "rho": RHO, "g": G}, source=UP1, locator=DEPTH)


def slope_check(r):
    run, fall = r.choice([6, 8, 10, 12, 15, 20]), r.choice([90, 120, 150, 180, 200, 240, 300])
    s = fall / 1000 / run * 100
    if not 0.8 <= s <= 3.5:
        raise Unsuitable
    return item(
        topic="practical", subtopic="drainage_layout", difficulty="intermediate", tags=["slope", "drain", "inspection"], syllabus="Practical Problems, A. Plan reading; Design, D. Sanitary drainage",
        text=f"A level shows that a drain falls {fall} mm over a length of {run} m. What is its slope?",
        answer=(s, f"{num(round(s, 3))}%"),
        wrong=[(s * 10, f"{num(round(s * 10, 3))}%", "This is a decimal error when changing millimeters to meters."),
               (s / 10, f"{num(round(s / 10, 3))}%", "This leaves out part of the factor 100 that makes a percent."),
               (run / fall * 100, f"{sig(run / fall * 100)}%", "This divides the length by the fall. Slope is fall over length."),
               (s * 2, f"{num(round(s * 2, 3))}%", "This is twice the measured slope.")],
        given=[f"Fall = {fall} mm = {num(fall / 1000)} m", f"Length = {run} m"], assumptions=["Uniform slope", "Length measured horizontally"],
        formula="Slope (%) = fall / length x 100",
        steps=[f"Fall = {fall} / 1,000 = {num(fall / 1000)} m", f"Slope = {num(fall / 1000)} / {run} x 100", f"Slope = {num(round(s, 3))}%"],
        explanation=f"Put both in meters, divide the fall by the length, and multiply by 100. The drain slopes {num(round(s, 3))}%, or {num(round(s * 10, 3))} mm per meter. Compare it with the plan and the plumbing code.",
        fn="slope_pct", inputs={"fall_mm": fall, "run_m": run}, source=PRE, locator="Section 6.1 (percent as a ratio with denominator 100)")


TEMPLATES = {f.__name__: f for f in (
    static_pressure, pump_power, simple_interest, base_pressure, pipe_lengths, offset_travel, storage_demand, two_pipes, sphere_volume, septic_length,
    job_estimate, thermal_expansion, invert_elevation, leak_loss, velocity_from_flow, roof_runoff, head_from_gauge, depreciation, water_heat, slope_check,
    unit_conversion, heating_time, fill_time, compound_amount, column_pressure, diagonal_run, reducer_velocity, cone_volume, book_value, flow_from_velocity,
    cylinder_volume, water_depth,
)}
