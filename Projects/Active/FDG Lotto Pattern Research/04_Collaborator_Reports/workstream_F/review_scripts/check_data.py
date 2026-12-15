# Independent parse of the raw TSV, compared with draw_history.csv
import csv, sys, collections, datetime as dtm
raw = sys.argv[1]; proc = sys.argv[2]
lines = open(raw, encoding="utf-8").read().split("\n")
if lines[-1] == "": lines = lines[:-1]
hdr = lines[0].split("\t"); print("header", hdr)
rows = []
for i, ln in enumerate(lines[1:], 1):
    f = ln.split("\t")
    assert len(f) == 5, (i, f)
    g, combo, d, jp, w = f
    m, dd, y = map(int, d.split("/"))
    nums = [int(x) for x in combo.split("-")]
    rows.append(dict(i=i, date=dtm.date(y, m, dd), nums=nums, jp=jp.replace(",", ""), w=int(w), g=g))
print("raw rows", len(rows))
bad = [r for r in rows if len(r["nums"]) != 6 or len(set(r["nums"])) != 6 or min(r["nums"]) < 1 or max(r["nums"]) > 58 or r["g"] != "Ultra Lotto 6/58"]
print("invalid rows", len(bad))
bydate = collections.defaultdict(list)
for r in rows: bydate[r["date"]].append(r)
dups = {d: v for d, v in bydate.items() if len(v) > 1}
for d, v in dups.items():
    same = all((x["nums"], x["jp"], x["w"]) == (v[0]["nums"], v[0]["jp"], v[0]["w"]) for x in v)
    print("dup date", d, [x["i"] for x in v], "identical" if same else "CONFLICT")
keep = [v[0] for d, v in sorted(bydate.items())]
print("kept", len(keep))
# out of order in raw
ooo = [(a["i"], a["date"], b["i"], b["date"]) for a, b in zip(rows, rows[1:]) if b["date"] < a["date"]]
print("raw order inversions", ooo)
P = list(csv.DictReader(open(proc, encoding="utf-8")))
print("processed rows", len(P))
assert len(P) == len(keep)
mism = 0
for r, p in zip(keep, P):
    pn = [int(p[f"number_{j}"]) for j in range(1, 7)]
    ok = (p["draw_date"] == r["date"].isoformat() and pn == r["nums"] and abs(float(p["jackpot_php"]) - float(r["jp"])) < 1e-6
          and int(p["jackpot_winners"]) == r["w"] and int(p["raw_row_index"]) == r["i"]
          and p["sorted_combination"] == "-".join(f"{n:02d}" for n in sorted(r["nums"])))
    if not ok:
        mism += 1; print("MISMATCH", r, p)
print("mismatches", mism)
# processed strictly increasing dates
ds = [p["draw_date"] for p in P]
print("strictly increasing:", all(a < b for a, b in zip(ds, ds[1:])))
# sorted-order fraction (published order ascending?) -- random order gives 1/720
asc = sum(1 for r in keep if r["nums"] == sorted(r["nums"]))
desc = sum(1 for r in keep if r["nums"] == sorted(r["nums"], reverse=True))
print("ascending published", asc, "descending", desc, "expected ~", len(keep) / 720)
# repeated combinations on different dates
c = collections.Counter(tuple(sorted(r["nums"])) for r in keep)
print("repeated sorted combos across dates", [(k, v) for k, v in c.items() if v > 1])
# near duplicates: same numbers set but different date, or rows sharing 5+ numbers with adjacent row
near = [(a["date"], b["date"], len(set(a["nums"]) & set(b["nums"]))) for a, b in zip(keep, keep[1:]) if len(set(a["nums"]) & set(b["nums"])) >= 4]
print("adjacent draws sharing >=4", near)
# weekday distribution
wd = collections.Counter(r["date"].strftime("%a") for r in keep)
print("weekdays", wd)
# index boundaries
print("idx 0", P[0]["draw_date"], "199", P[199]["draw_date"], "200", P[200]["draw_date"], "999", P[999]["draw_date"], "1000", P[1000]["draw_date"], "last", P[-1]["draw_date"])
# jackpot monotonic check with no winner
for a, b in zip(keep, keep[1:]):
    if a["w"] == 0 and float(b["jp"]) < float(a["jp"]):
        print("jackpot decrease w/o winner", a["date"], a["jp"], b["date"], b["jp"])
    if a["w"] > 0 and float(b["jp"]) > float(a["jp"]) and float(b["jp"]) > 60e6:
        print("jackpot did not reset after win?", a["date"], a["jp"], a["w"], b["date"], b["jp"])
