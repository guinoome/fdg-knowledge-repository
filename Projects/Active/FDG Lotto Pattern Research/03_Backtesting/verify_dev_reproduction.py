"""Regenerate the development predictions of all 46 registered variants under the
current code and compare their digests with the committed development run.

Run from the project root:  python 03_Backtesting/verify_dev_reproduction.py
Exit code 1 on any mismatch."""
import json, sys
from pathlib import Path
sys.path.insert(0, ".")
from lotto_lab import backtest as bt, data as dt
from lotto_lab.cli import registry, phase_indices, PROTOCOL, code_sha256
from lotto_lab.game import load_game

game = load_game("config/ul658.json")
ds = dt.load_canonical("01_Data/processed/draw_history.csv")
labels = [d.isoformat() for d in ds.dates]
dev = json.loads(Path("03_Backtesting/runs/dev_946da82ef6ef_seed20261216/run.json").read_text(encoding="utf-8"))
want = {s["key"]: s["predictions_sha256"] for s in dev["scores"]}
idx = phase_indices("dev", ds.n)
bad, n = [], 0
for fam in registry().values():
    for st in fam:
        ps = bt.generate(ds.draws, idx, st, game, PROTOCOL["K"], PROTOCOL["master_seed"], labels)
        n += 1
        if ps.sha256 != want[st.key]:
            bad.append(st.key)
print(f"code {code_sha256()}; development run code {dev['code_sha256']}")
print(f"{n} variants checked; mismatches: {bad if bad else 'none'}")
sys.exit(1 if bad else 0)
