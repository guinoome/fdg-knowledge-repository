import sys, json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from lotto_lab import ledger as lg
d = Path(sys.argv[2]); d.mkdir(exist_ok=True)
def pred(target, t): return lg.prediction_entry(target, "m", "f", {}, t, None, "DS", "sha", "x", "code", 1, "t")
tgt = date(2026, 12, 18)
p = d / "l1.jsonl"; p.unlink(missing_ok=True)
for t in ([[1,2,3,4,5,6]], [[7,8,9,10,11,12]], [[13,14,15,16,17,18]]): lg.append(p, pred(tgt, t))
lines = p.read_text().splitlines()
p.write_text("\n".join(lines[:2]) + "\n"); print("tail truncation detected:", not lg.verify(p)["ok"])
# wholesale rewrite with a backdated timestamp after the draw
p2 = d / "l2.jsonl"; p2.unlink(missing_ok=True)
e = pred(date(2026, 12, 13), [[1, 2, 3, 4, 5, 6]]); e["created_at_utc"] = "2026-12-13T12:59:59+00:00"
lg.append(p2, e); print("forged backdated entry (written after the draw) passes verify:", lg.verify(p2)["ok"])
# late prediction is still scored by score_entries
p3 = d / "l3.jsonl"; p3.unlink(missing_ok=True)
lg.append(p3, pred(date(2020, 1, 3), [[1, 2, 3, 4, 5, 6]]))
print("late entry flagged:", not lg.verify(p3)["ok"], "; but score_entries still scores it:", len(lg.score_entries(p3, date(2020, 1, 3), [1, 2, 3, 4, 5, 6])))
print("score_entries accepts invalid result [1,1,1,1,1,99]:", lg.score_entries(p3, date(2020, 1, 3), [1, 1, 1, 1, 1, 99])[0]["matches_per_ticket"])
# naive timestamp crash?
p4 = d / "l4.jsonl"; p4.unlink(missing_ok=True)
e = pred(tgt, [[1,2,3,4,5,6]]); e["created_at_utc"] = "2026-12-16T00:00:00"; lg.append(p4, e)
try: print(lg.verify(p4))
except Exception as ex: print("naive timestamp -> verify raises", type(ex).__name__, ex)
