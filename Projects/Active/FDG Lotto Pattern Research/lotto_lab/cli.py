"""Command line: python -m lotto_lab <command> [options]

Commands (run from the project folder; --root is where outputs are written):
  ingest      raw archive -> validated canonical dataset + data-quality report
  audit       descriptive statistics + pre-registered randomness test battery
  backtest    walk-forward evaluation: --phase dev | holdout | full
  calibrate   size check of the backtest tests on simulated fair lotteries
  power       detection power on simulated biased lotteries
  economics   expected value per ticket and break-even jackpot
  predict     write hash-chained candidate tickets for a future draw to the ledger
  score       record an official result and score the ledger's predictions for it
  verify      verify the ledger's hash chain
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np

from . import audit as au
from . import backtest as bt
from . import data as dt
from . import economics as ec
from . import ledger as lg
from . import power as pw
from .game import load_game
from .strategies import registry

PROTOCOL = {"version": "PREREG-v1", "burn_in": 200, "dev_end": 1000, "K": 10, "alpha": 0.05,
            "master_seed": 20261216}
PKG = Path(__file__).resolve().parent


def code_sha256() -> str:
    h = hashlib.sha256()
    for f in sorted(PKG.glob("*.py")):
        h.update(f.name.encode())
        h.update(f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def wjson(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=_default) + "\n", encoding="utf-8")


def _default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (date, datetime)):
        return o.isoformat()
    raise TypeError(type(o))


def wtext(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def fmt(x, nd=3):
    if x is None:
        return "-"
    if isinstance(x, float):
        if x != 0 and (abs(x) < 10 ** -nd or abs(x) >= 1e6):
            return f"{x:.{nd}e}"
        return f"{x:.{nd}f}"
    return str(x)


def pfmt(p):
    if p is None:
        return "-"
    return f"{p:.4f}" if p >= 0.0001 else f"{p:.1e}"


# ---- ingest -------------------------------------------------------------------------
def cmd_ingest(a) -> None:
    game = load_game(a.game)
    root = Path(a.root)
    cap = json.loads(Path(a.capture).read_text(encoding="utf-8"))
    raw_sha = dt.sha256_file(a.raw)
    if raw_sha != cap["sha256_table_tsv"]:
        sys.exit(f"raw table SHA-256 {raw_sha} != capture record {cap['sha256_table_tsv']}")
    header, rows = dt.read_raw_table(a.raw)
    draws, issues = dt.parse_rows(header, rows, game, cap["game_label"])
    accepted, v_issues = dt.validate(draws, game)
    issues += v_issues
    periods = dt.schedule_periods(accepted)
    rv = dt.assign_rule_versions(accepted, periods, game)
    issues += dt.off_schedule_draws(accepted, periods)
    missing = dt.missing_scheduled_dates(accepted, periods)
    events = dt.jackpot_events(accepted)
    csv_text = dt.canonical_csv(accepted, rv, game, cap["url"], raw_sha, cap["captured_at_utc"])
    out_csv = root / "01_Data/processed/draw_history.csv"
    wtext(out_csv, csv_text)
    ds_sha = dt.sha256_bytes(csv_text.encode("utf-8"))
    version = {"dataset_version": f"UL658-DS1-{ds_sha[:12]}", "dataset_sha256": ds_sha,
               "raw_table_sha256": raw_sha, "raw_page_html_sha256": cap.get("sha256_page_html"),
               "n_raw_rows": len(rows), "n_accepted": len(accepted),
               "first_draw": accepted[0].draw_date.isoformat(), "last_draw": accepted[-1].draw_date.isoformat(),
               "source_url": cap["url"], "captured_at_utc": cap["captured_at_utc"], "built_at_utc": now(),
               "code_sha256": code_sha256()}
    wjson(root / "01_Data/DATASET_VERSION.json", version)
    counts = {}
    for i in issues:
        counts.setdefault(i.severity, {}).setdefault(i.code, 0)
        counts[i.severity][i.code] += 1
    dq = {"version": version, "issue_counts": counts, "issues": [i.as_dict() for i in issues],
          "schedule_periods": periods, "missing_scheduled_runs": missing, "jackpot_events": events}
    wjson(root / "01_Data/data_quality.json", dq)
    wtext(root / "01_Data/DATA_QUALITY_REPORT.md", render_quality(dq))
    log(f"ingest: {len(accepted)}/{len(rows)} rows accepted; dataset {version['dataset_version']}")


def render_quality(dq: dict) -> str:
    v = dq["version"]
    L = ["# Data quality report: Ultra Lotto 6/58 draw history", "",
         "Generated by `python -m lotto_lab ingest`. Do not edit by hand; re-run to regenerate.", "",
         "## Dataset", "", "| Field | Value |", "|---|---|"]
    for k in ("dataset_version", "dataset_sha256", "raw_table_sha256", "raw_page_html_sha256", "n_raw_rows",
              "n_accepted", "first_draw", "last_draw", "source_url", "captured_at_utc", "built_at_utc"):
        L.append(f"| {k} | `{v[k]}` |")
    L += ["", "## Issue summary", ""]
    if not dq["issue_counts"]:
        L.append("No issues of any severity.")
    else:
        L += ["| Severity | Code | Count |", "|---|---|---|"]
        for sev in ("ERROR", "WARN", "INFO"):
            for code, n in sorted(dq["issue_counts"].get(sev, {}).items()):
                L.append(f"| {sev} | {code} | {n} |")
    errs = [i for i in dq["issues"] if i["severity"] == "ERROR"]
    L += ["", f"Rows rejected (ERROR): **{len(errs)}**. Rejected rows are excluded from the canonical dataset and "
          "listed below; nothing is silently corrected.", ""]
    if dq["issues"]:
        L += ["### All issues", "", "| Severity | Code | Raw row | Draw | Detail |", "|---|---|---|---|---|"]
        for i in dq["issues"]:
            L.append(f"| {i['severity']} | {i['code']} | {i['raw_index'] or '-'} | {i['draw_id'] or '-'} | {i['message']} |")
    L += ["", "## Draw schedule periods (inferred from the archive)", "",
          "These are inferred from which weekdays carry draws, not from an official rule document.", "",
          "| Rule version | Weekdays | First draw | Last draw | Draws |", "|---|---|---|---|---|"]
    for p in dq["schedule_periods"]:
        L.append(f"| {p.get('rule_version', '')} | {', '.join(p['weekdays'])} | {p['first_draw']} | {p['last_draw']} | {p['n_draws']} |")
    L += ["", "## Scheduled draw days with no published result", "",
          "Holidays, suspensions, or archive gaps. Recorded, not filled in.", "",
          "| From | To | Scheduled draws missed |", "|---|---|---|"]
    for m in dq["missing_scheduled_runs"]:
        L.append(f"| {m['from']} | {m['to']} | {m['n_missed']} |")
    L += ["", "## Jackpot wins in the archive", "",
          "| Draw date | Combination (sorted) | Jackpot (PHP) | Winners | Next jackpot (PHP) |", "|---|---|---|---|---|"]
    for e in dq["jackpot_events"]:
        L.append(f"| {e['draw_date']} | {e['combination']} | {e['jackpot_php']} | {e['winners']} | {e['next_draw_jackpot_php']} |")
    return "\n".join(L) + "\n"


# ---- audit --------------------------------------------------------------------------
def cmd_audit(a) -> None:
    game = load_game(a.game)
    root = Path(a.root)
    ds = dt.load_canonical(a.data)
    cache = Path(a.cache)
    cache.mkdir(parents=True, exist_ok=True)
    null_path = cache / f"audit_null_n{ds.n}_B{a.sims}_s{a.seed}.npy"
    t0 = time.time()
    if null_path.exists():
        null = np.load(null_path)
    else:
        null = au.null_distribution(game, ds.n, a.sims, a.seed)
        np.save(null_path, null)
    res = au.run_audit(ds.draws, game, a.sims, a.seed, null=null)
    het = au.heterogeneity_bound(res, game, ds.n)
    desc = au.describe(ds.draws, game)
    rows = []
    for j, (tid, name, text) in enumerate(au.TESTS):
        nm, nsd = float(res.null[:, j].mean()), float(res.null[:, j].std(ddof=1))
        rows.append({"test_id": tid, "name": name, "description": text, "observed": float(res.observed[j]),
                     "null_mean": nm, "null_sd": nsd, "z": (float(res.observed[j]) - nm) / nsd if nsd > 0 else 0.0,
                     "p_mc": float(res.p_mc[j]), "p_holm": float(res.p_holm[j]), "q_bh": float(res.q_bh[j])})
    # exploratory, outside the pre-registered family (deviation D2): lower tails, bridge CUSUM, simulated bound
    for j, r in enumerate(rows):
        r["p_lower_exploratory"] = au.mc_pvalue_lower(float(res.observed[j]), res.null[:, j])
        r["p_two_sided_exploratory"] = min(1.0, 2 * min(r["p_mc"], r["p_lower_exploratory"]))
    p2 = np.array([r["p_two_sided_exploratory"] for r in rows])
    for r, ph2 in zip(rows, au.holm(p2)):
        r["p_two_sided_holm_exploratory"] = float(ph2)
    bc_null = au.bridge_cusum_null(game, ds.n, 2000, a.seed)
    bc_obs = au.bridge_cusum(ds.draws, game.n_numbers)
    exploratory = {"bridge_cusum": {"observed": bc_obs, "null_mean": float(bc_null.mean()), "null_sd": float(bc_null.std(ddof=1)),
                                    "p_mc": au.mc_pvalue(bc_obs, bc_null), "n_sims": int(bc_null.size)},
                   "heterogeneity_sim": au.heterogeneity_upper_sim(float(res.observed[0]), game, ds.n, a.seed)}
    out = {"dataset_sha256": ds.sha256, "n_draws": ds.n, "n_sims": res.n_sims, "seed": a.seed,
           "first_draw": ds.dates[0].isoformat(), "last_draw": ds.dates[-1].isoformat(),
           "code_sha256": code_sha256(), "run_at_utc": now(), "tests": rows, "heterogeneity": het,
           "n_reject_holm_0.05": int((res.p_holm < 0.05).sum()), "exploratory": exploratory,
           "runtime_s": round(time.time() - t0, 1)}
    wjson(root / "02_Research/hypothesis_tests/randomness_audit.json", out)
    wjson(root / "02_Research/descriptive_statistics/descriptive.json", desc)
    wtext(root / "02_Research/hypothesis_tests/RANDOMNESS_AUDIT.md", render_audit(out))
    wtext(root / "02_Research/descriptive_statistics/DESCRIPTIVE_STATISTICS.md", render_describe(desc, game))
    log(f"audit: {out['n_reject_holm_0.05']} of {len(rows)} tests rejected after Holm; {out['runtime_s']}s")


def render_audit(o: dict) -> str:
    L = ["# Randomness audit: is the draw history consistent with a fair draw?", "",
         "Generated by `python -m lotto_lab audit`. Pre-registered in `00_Governance/PREREGISTRATION_v1.md`.", "",
         f"- Draws tested: **{o['n_draws']}** ({o['first_draw']} to {o['last_draw']}), dataset `{o['dataset_sha256'][:16]}...`",
         f"- Null hypothesis: every draw is an independent, uniformly random sample of 6 distinct numbers from 1-58.",
         f"- p-values: Monte Carlo, {o['n_sims']:,} datasets simulated under the null (seed {o['seed']}).",
         f"- Multiple testing: Holm family-wise correction over all {len(o['tests'])} tests; Benjamini-Hochberg q also shown.",
         f"- **Tests rejecting the fair-draw null after Holm correction at 0.05: {o['n_reject_holm_0.05']} of {len(o['tests'])}.**", "",
         "| ID | Test | Observed | Null mean | Null SD | z | p (MC) | p (Holm) | q (BH) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in o["tests"]:
        L.append(f"| {r['test_id']} | {r['description']} | {fmt(r['observed'], 2)} | {fmt(r['null_mean'], 2)} | "
                 f"{fmt(r['null_sd'], 2)} | {r['z']:+.2f} | {pfmt(r['p_mc'])} | {pfmt(r['p_holm'])} | {pfmt(r['q_bh'])} |")
    h = o["heterogeneity"]
    ex = o.get("exploratory")
    L += ["", "## How unequal could the numbers really be?", "",
          f"Fair inclusion probability per number: {h['p_incl']:.5f} (6/58).",
          f"Method-of-moments estimate of the spread of true per-number probabilities: tau = {h['tau_hat']:.5f} "
          f"({100 * h['relative_tau_hat']:.1f}% of 6/58)."]
    if ex and ex["heterogeneity_sim"]["relative_spread_upper"] is not None:
        hs = ex["heterogeneity_sim"]
        L += [f"One-sided 95% upper bound, by simulation (deviation D2): spread <= {hs['absolute_spread_upper']:.5f} "
              f"(**{100 * hs['relative_spread_upper']:.1f}% of 6/58**), from {hs['sims_per_point']:,} simulated lotteries "
              "per grid point. The registered method-of-moments bound "
              f"({100 * h['relative_tau_upper95']:.1f}%) is too tight because the observed frequencies are more even than "
              "typical (A01 below its null mean) and is superseded."]
    else:
        L += [f"One-sided 95% upper bound (method of moments): tau <= {h['tau_upper95']:.5f} "
              f"({100 * h['relative_tau_upper95']:.1f}% of 6/58)."]
    L += ["", "A spread inside this bound cannot be distinguished from luck with this many draws. See the power analysis "
          "for what that means for any strategy that tries to exploit it.", ""]
    if ex:
        bc = ex["bridge_cusum"]
        L += ["## Exploratory checks (not part of the pre-registered family)", "",
              "Added after red-team review (deviation D2). They cannot change the verdict above; they are reported so "
              "that nothing is hidden.", "",
              "**Too regular?** The registered tests are upper-tail only. Lower-tail p-values ask whether the draws are "
              "more even or regular than chance would produce:", "",
              "| ID | p (upper, registered) | p (lower) | p (two-sided) | two-sided, Holm over 19 |", "|---|---|---|---|---|"]
        for r in o["tests"]:
            L.append(f"| {r['test_id']} | {pfmt(r['p_mc'])} | {pfmt(r['p_lower_exploratory'])} | "
                     f"{pfmt(r['p_two_sided_exploratory'])} | {pfmt(r['p_two_sided_holm_exploratory'])} |")
        L += ["", f"**Drift against each number's own rate (Brownian-bridge CUSUM).** A17 measures drift against the fixed "
              f"rate 6/58, so it partly re-tests overall frequency. The bridge version: observed {bc['observed']:.3f}, "
              f"null mean {bc['null_mean']:.3f} (SD {bc['null_sd']:.3f}), p = {pfmt(bc['p_mc'])} "
              f"({bc['n_sims']:,} simulations).", ""]
    return "\n".join(L)


def render_describe(d: dict, game) -> str:
    n = d["n_draws"]
    L = ["# Descriptive statistics: Ultra Lotto 6/58", "",
         "Generated by `python -m lotto_lab audit`. **Description only.** None of these figures is evidence that a "
         "number is more or less likely next time; that question is tested in the randomness audit and the backtests.", "",
         f"Draws described: {n}.", "",
         "## Number frequencies", "",
         f"Expected count per number under a fair draw: {n * 6 / 58:.1f} (SD {np.sqrt(n * 6 / 58 * 52 / 58):.1f}).", "",
         "| Number | Count | z | | Number | Count | z |", "|---|---|---|---|---|---|---|"]
    f = d["frequency"]
    half = (len(f) + 1) // 2
    for i in range(half):
        a = f[i]
        b = f[i + half] if i + half < len(f) else None
        L.append(f"| {a['number']} | {a['count']} | {a['z']:+.2f} | | " +
                 (f"{b['number']} | {b['count']} | {b['z']:+.2f} |" if b else " | | |"))
    L += ["", f"Most frequent (all draws): {', '.join(map(str, d['frequency_most']))}.",
          f"Least frequent (all draws): {', '.join(map(str, d['frequency_least']))}.", "",
          "## Recent windows", "", "| Window (draws) | Expected per number | Most frequent | Least frequent |", "|---|---|---|---|"]
    for w, v in d["windows"].items():
        L.append(f"| {w} | {v['expected']:.2f} | {', '.join(map(str, v['top']))} | {', '.join(map(str, v['bottom']))} |")
    L += ["", f"Longest current gaps (draws since last seen): {', '.join(map(str, d['longest_current_gaps']))}.", "",
          "## Pairs and triples", "", f"Expected count of any specific pair: {d['pair_expected']:.2f}; "
          f"of any specific triple: {d['triple_expected']:.3f}.", "", "| Pair | Count |", "|---|---|"]
    for p in d["top_pairs"]:
        L.append(f"| {p['pair'][0]}-{p['pair'][1]} | {p['count']} |")
    L += ["", "| Triple | Count |", "|---|---|"]
    for t in d["top_triples"]:
        L.append(f"| {'-'.join(map(str, t['triple']))} | {t['count']} |")
    s = d["sum"]
    L += ["", "With 1,653 pairs and 30,856 triples, the largest counts are always well above the average by chance alone; "
          "the randomness audit compares them with their simulated null distribution (tests A04, A06).", "",
          "## Structure of each draw", "",
          f"Sum of six numbers: mean {s['mean']:.1f} (fair {s['null_mean']:.1f}), SD {s['sd']:.1f} (fair {s['null_sd']:.1f}), "
          f"range {s['min']}-{s['max']}.", "", "| Count in draw | 0 | 1 | 2 | 3 | 4 | 5 | 6 |", "|---|---|---|---|---|---|---|---|"]
    def row(label, obs, exp):
        return f"| {label} | " + " | ".join(f"{o} ({e:.0f})" for o, e in zip(obs, exp)) + " |"
    L.append(row("Odd numbers: observed (expected)", d["odd_dist"], d["odd_expected"]))
    L.append(row("Low numbers 1-29: observed (expected)", d["low_dist"], d["low_expected"]))
    L.append(row("Adjacent pairs: observed (expected)", d["adjacent_dist"] + [""], d["adjacent_expected"] + [0]))
    L.append(row("Repeats from previous draw: observed (expected)", d["lag1_overlap_dist"], d["lag1_overlap_expected"]))
    L += ["", f"Mean numbers repeated from the previous draw: {d['lag1_overlap_mean']:.3f} (fair {d['lag1_overlap_null_mean']:.3f}).", ""]
    return "\n".join(L).replace("| ( 0) |", "| - |")


# ---- backtest -----------------------------------------------------------------------
def phase_indices(phase: str, n: int) -> np.ndarray:
    b, d = PROTOCOL["burn_in"], PROTOCOL["dev_end"]
    if phase == "dev":
        return np.arange(b, d)
    if phase == "holdout":
        return np.arange(d, n)
    if phase == "full":
        return np.arange(b, n)
    raise ValueError(phase)


def select_variants(dev_scores: list[dict]) -> dict[str, str]:
    """Pre-registered rule: per family, the variant with the best development score
    (M1 total for marginal forecasters, M2 z for ticket constructors)."""
    best: dict[str, tuple[float, str]] = {}
    for s in dev_scores:
        crit = s["m1"]["observed"] if s["m1"] else s["m2"]["z"]
        if s["family"] not in best or crit > best[s["family"]][0]:
            best[s["family"]] = (crit, s["key"])
    return {fam: key for fam, (c, key) in best.items()}


def score_to_dict(sc) -> dict:
    return {"key": sc.key, "family": sc.family, "variant": sc.variant, "kind": sc.kind, "n_draws": sc.n_draws,
            "n_tickets": sc.n_tickets, "m1": sc.m1, "m2": sc.m2, "tiers": sc.tiers, "conviction": sc.conviction,
            "halves": sc.halves, "predictions_sha256": sc.sha256}


def cmd_backtest(a) -> None:
    game = load_game(a.game)
    root = Path(a.root)
    ds = dt.load_canonical(a.data)
    t_idx = phase_indices(a.phase, ds.n)
    reg = registry()
    labels = [d.isoformat() for d in ds.dates]
    selection = None
    run_id = f"{a.phase}_{ds.sha256[:12]}_seed{PROTOCOL['master_seed']}"
    run_dir = root / f"03_Backtesting/runs/{run_id}"
    if a.phase == "holdout":
        if (run_dir / "run.json").exists() or (run_dir / "predictions_manifest.json").exists():
            sys.exit(f"the holdout is opened once: {run_dir} already exists. Never re-run or overwrite it.")
        dev = json.loads(Path(a.dev_run).read_text(encoding="utf-8"))
        if dev["dataset_sha256"] != ds.sha256:
            sys.exit("development run used a different dataset")
        selection = select_variants(dev["scores"])
        keys = set(selection.values())
        strategies = [s for fam in reg.values() for s in fam if s.key in keys]
        if dev["code_sha256"] != code_sha256():
            # the code changed since the development run: prove the selected methods did not, by
            # regenerating their development predictions and comparing digests
            dev_idx = phase_indices("dev", ds.n)
            want = {s["key"]: s["predictions_sha256"] for s in dev["scores"]}
            for st in strategies:
                ps = bt.generate(ds.draws, dev_idx, st, game, PROTOCOL["K"], PROTOCOL["master_seed"], labels)
                if ps.sha256 != want[st.key]:
                    sys.exit(f"{st.key}: development predictions differ under the current code; stop and investigate")
            log(f"development predictions of all {len(strategies)} selected methods reproduce bit-for-bit under current code")
    else:
        strategies = [s for fam in reg.values() for s in fam]

    def freeze(preds):
        run_dir.mkdir(parents=True, exist_ok=True)
        wjson(run_dir / "predictions_manifest.json",
              {"run_id": run_id, "frozen_at_utc": now(), "code_sha256": code_sha256(), "dataset_sha256": ds.sha256,
               "note": "written after every prediction set was generated and before any was scored",
               "predictions": {ps.key: ps.sha256 for ps in preds}})
        if a.phase == "holdout":
            arrs = {}
            for i, ps in enumerate(preds):
                arrs[f"tickets_{i}"] = ps.tickets.astype(np.int8)
                if ps.pi is not None:
                    arrs[f"pi_{i}"] = ps.pi
            arrs["keys"] = np.array([ps.key for ps in preds])
            arrs["t_index"] = preds[0].t_index
            np.savez_compressed(run_dir / "predictions.npz", **arrs)
        log(f"{len(preds)} prediction sets frozen and written before scoring")

    t0 = time.time()
    preds, scores = bt.run_period(ds.draws, t_idx, strategies, game, PROTOCOL["K"], PROTOCOL["master_seed"],
                                  a.B, a.phase, labels, tier_mc=a.phase == "holdout", progress=log,
                                  on_frozen=freeze)
    sd = [score_to_dict(s) for s in scores]
    run = {"run_id": run_id, "phase": a.phase, "protocol": PROTOCOL, "dataset_sha256": ds.sha256,
           "code_sha256": code_sha256(), "run_at_utc": now(), "B": a.B,
           "targets": {"first_index": int(t_idx[0]), "last_index": int(t_idx[-1]), "n": int(t_idx.size),
                       "first_date": labels[t_idx[0]], "last_date": labels[t_idx[-1]]},
           "selection": selection, "scores": sd, "runtime_s": round(time.time() - t0, 1)}
    if a.phase == "holdout":
        run["confirmatory"] = confirmatory(sd, json.loads(Path(a.dev_run).read_text(encoding="utf-8"))["scores"])
    wjson(run_dir / "run.json", run)
    name = {"dev": "BACKTEST_DEVELOPMENT.md", "holdout": "BACKTEST_HOLDOUT_CONFIRMATORY.md",
            "full": "BACKTEST_FULL_EXPLORATORY.md"}[a.phase]
    wtext(root / f"03_Backtesting/{name}", render_backtest(run, game))
    log(f"backtest {a.phase}: {len(sd)} methods, {t_idx.size} draws, {run['runtime_s']}s -> {run_id}")


def confirmatory(hold: list[dict], dev: list[dict]) -> dict:
    devmap = {s["key"]: s for s in dev}
    tests = []
    for s in hold:
        if s["family"] == "uniform":
            continue
        for metric in ("m1", "m2"):
            if s[metric] is None:
                continue
            d = devmap[s["key"]][metric]
            # beats uniform in absolute terms: M1 gain > 0 nats; M2 more matches than the fair expectation
            beats = s[metric]["observed"] > (0.0 if metric == "m1" else s[metric]["null_mean"])
            tests.append({"key": s["key"], "family": s["family"], "metric": metric, "z": s[metric]["z"],
                          "p_mc": s[metric]["p_mc"], "dev_z": d["z"], "observed": s[metric]["observed"],
                          "beats_uniform": bool(beats),
                          "half_z": [s["halves"]["first"][f"{metric}_z"], s["halves"]["second"][f"{metric}_z"]]})
    p = np.array([t["p_mc"] for t in tests])
    ph, qb = au.holm(p), au.benjamini_hochberg(p)
    for t, a, b in zip(tests, ph, qb):
        t["p_holm"], t["q_bh"] = float(a), float(b)
        # PREREG-v1 section 4.6 conditions 1-3, plus deviation D2 condition 4 (beats_uniform)
        t["edge_supported"] = bool(a < PROTOCOL["alpha"] and t["dev_z"] > 0 and min(t["half_z"]) > 0
                                   and t["beats_uniform"])
    return {"n_tests": len(tests), "tests": tests, "n_supported": sum(t["edge_supported"] for t in tests),
            "verdict": "EDGE_SUPPORTED_FOR_REVIEW" if any(t["edge_supported"] for t in tests) else "NO_PREDICTIVE_EDGE_DEMONSTRATED"}


def render_backtest(run: dict, game) -> str:
    ph = run["phase"]
    tg = run["targets"]
    title = {"dev": "Development period (exploratory, used only to pick one variant per family)",
             "holdout": "Holdout period (confirmatory, opened once)",
             "full": "Full post-burn-in period (exploratory)"}[ph]
    K = run["protocol"]["K"]
    L = [f"# Walk-forward backtest: {title}", "",
         "Generated by `python -m lotto_lab backtest`. Protocol: `00_Governance/PREREGISTRATION_v1.md`.", "",
         f"- Target draws: **{tg['n']}** ({tg['first_date']} to {tg['last_date']}); each predicted from earlier draws only.",
         f"- Tickets per method per draw: {K}; total tickets per method: {tg['n'] * K:,}.",
         f"- Fair expectation: {game.expected_matches_per_ticket():.4f} matches per ticket; "
         f"P(>=3 matches) = {sum(game.match_pmf()[3:]):.5f}.",
         f"- Null distributions: {run['B']:,} random redraws of every target (Monte Carlo), plus normal approximation.",
         f"- Run `{run['run_id']}`, dataset `{run['dataset_sha256'][:16]}...`, code `{run['code_sha256'][:16]}...`.", ""]
    if ph == "holdout":
        c = run["confirmatory"]
        L += [f"## Verdict: **{c['verdict']}**", "",
              f"{c['n_tests']} confirmatory tests, Holm family-wise correction at {run['protocol']['alpha']}. "
              "A method counts only if its Holm-adjusted p < 0.05 **and** it was also ahead in development **and** "
              "ahead in both halves of the holdout **and** it actually beat the uniform baseline (M1 gain > 0; "
              "M2 matches above the fair expectation; deviation D2).", "",
              "| Method (selected on development) | Metric | Observed | z | p (MC) | p (Holm) | q (BH) | Dev z | Holdout halves z | Beats uniform? | Edge? |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for t in sorted(c["tests"], key=lambda t: t["p_mc"]):
            L.append(f"| {t['key']} | {t['metric'].upper()} | {t['observed']:+.2f} | {t['z']:+.2f} | {pfmt(t['p_mc'])} | "
                     f"{pfmt(t['p_holm'])} | {pfmt(t['q_bh'])} | {t['dev_z']:+.2f} | "
                     f"{t['half_z'][0]:+.2f} / {t['half_z'][1]:+.2f} | {'yes' if t['beats_uniform'] else 'no'} | "
                     f"{'YES' if t['edge_supported'] else 'no'} |")
        L.append("")
    L += ["## M1: forecast skill (log-score gain vs the uniform forecast)", "",
          "Gain > 0 = the method's probabilities fitted the actual draws better than '6/58 for every number'. "
          "Under a fair draw every non-uniform forecast has a negative expected gain (the null mean). The z and p "
          "compare the gain with that null: a high z means the forecast tracked the draws more than chance allows, "
          "but it beats the uniform forecast only if the gain itself is positive.", "",
          "| Method | Gain (nats) | per draw | Null mean | Null SD | z | p (MC) |", "|---|---|---|---|---|---|---|"]
    for s in sorted([s for s in run["scores"] if s["m1"]], key=lambda s: -s["m1"]["z"]):
        m = s["m1"]
        L.append(f"| {s['key']} | {m['observed']:+.2f} | {m['mean_gain_per_draw']:+.5f} | {m['null_mean']:+.2f} | "
                 f"{m['null_sd']:.2f} | {m['z']:+.2f} | {pfmt(m.get('p_mc'))} |")
    L += ["", f"## M2: matches over {K} tickets per draw", "",
          "| Method | Matches | Expected | per ticket | z | p (MC) | >=3 | >=3 exp. | >=4 | >=5 | 6 | Conviction ticket z |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in sorted(run["scores"], key=lambda s: -s["m2"]["z"]):
        m, t = s["m2"], s["tiers"]
        L.append(f"| {s['key']} | {m['observed']:.0f} | {m['null_mean']:.1f} | {m['observed_per_ticket']:.4f} | "
                 f"{m['z']:+.2f} | {pfmt(m.get('p_mc'))} | {t['ge3']} | {t['ge3_expected']:.1f} | {t['ge4']} | "
                 f"{t['ge5']} | {t['ge6']} | {s['conviction']['z']:+.2f} |")
    if ph == "holdout":
        L += ["", "Prize-tier p-values (Monte Carlo, tickets with 3+ matches):", ""]
        for s in run["scores"]:
            if "ge3_p_mc" in s["tiers"]:
                L.append(f"- {s['key']}: {s['tiers']['ge3']} vs {s['tiers']['ge3_expected']:.1f} expected, p = {pfmt(s['tiers']['ge3_p_mc'])}")
    if ph == "dev":
        sel = select_variants(run["scores"])
        L += ["", "## Variants carried to the holdout (pre-registered selection rule)", "",
              "| Family | Selected variant |", "|---|---|"]
        for fam, key in sel.items():
            L.append(f"| {fam} | {key} |")
    L += ["", "Every method, every variant and every result above is reported, including the failures. "
          "Prediction sets are hashed before scoring; digests are in the run file.", ""]
    return "\n".join(L)


# ---- calibrate / power ---------------------------------------------------------------
def cmd_calibrate(a) -> None:
    game = load_game(a.game)
    root = Path(a.root)
    ds = dt.load_canonical(a.data)
    res = pw.calibrate(game, ds.n, PROTOCOL["dev_end"], a.sims, PROTOCOL["K"], a.B, PROTOCOL["master_seed"], progress=log)
    null = np.load(Path(a.cache) / f"audit_null_n{ds.n}_B{a.audit_sims}_s{PROTOCOL['master_seed']}.npy")
    res["audit"] = pw.calibrate_audit(game, ds.n, null, a.audit_cal, PROTOCOL["master_seed"])
    res["run_at_utc"], res["code_sha256"] = now(), code_sha256()
    wjson(root / "03_Backtesting/calibration.json", res)
    log("calibration done")


def cmd_power(a) -> None:
    game = load_game(a.game)
    root = Path(a.root)
    ds = dt.load_canonical(a.data)
    null = np.load(Path(a.cache) / f"audit_null_n{ds.n}_B{a.audit_sims}_s{PROTOCOL['master_seed']}.npy")
    deltas = [0.05, 0.1, 0.15, 0.2, 0.3, 0.5]
    res = pw.power_curve(game, ds.n, PROTOCOL["dev_end"], null[:, 0], deltas, 6, a.sims, PROTOCOL["K"], PROTOCOL["master_seed"])
    res["run_at_utc"], res["code_sha256"] = now(), code_sha256()
    wjson(root / "03_Backtesting/power.json", res)
    cal_path = root / "03_Backtesting/calibration.json"
    cal = json.loads(cal_path.read_text(encoding="utf-8")) if cal_path.exists() else None
    wtext(root / "03_Backtesting/POWER_AND_CALIBRATION.md", render_power(res, cal, game))
    log("power done")


def render_power(pw_: dict, cal: dict | None, game) -> str:
    L = ["# Does the harness work? Calibration and power", "",
         "Generated by `python -m lotto_lab calibrate` and `power`.", ""]
    if cal:
        L += ["## 1. Size: on simulated fair lotteries the tests must fire about 5% of the time", "",
              f"{cal['n_sims']} fair histories of {cal['n_draws']} draws; methods scored on draws {cal['t_start']}+ "
              f"with {cal['B']:,} Monte Carlo redraws each.", "",
              "| Method | M1 rate p<0.05 | M1 KS-uniform p | M2 rate p<0.05 | M2 KS-uniform p |", "|---|---|---|---|---|"]
        for key, v in cal["summary"].items():
            if key.startswith("_"):
                continue
            m1 = v.get("m1_p_mc", {})
            m2 = v.get("m2_p_mc", {})
            L.append(f"| {key} | {fmt(m1.get('rate_below_0.05'))} | {fmt(m1.get('ks_uniform_p'))} | "
                     f"{fmt(m2.get('rate_below_0.05'))} | {fmt(m2.get('ks_uniform_p'))} |")
        pooled = cal["summary"]["_pooled"]
        L += ["", f"Pooled over all methods and metrics: {pooled['n']} p-values, {100 * pooled['rate_below_0.05']:.1f}% below 0.05, "
              f"{100 * pooled['rate_below_0.01']:.1f}% below 0.01 (nominal 5% and 1%).", "",
              f"Audit battery on {cal['audit']['n_sims']} fresh fair histories: family-wise Holm rejection rate "
              f"{100 * cal['audit']['familywise_holm_rejection_rate']:.1f}% (nominal at most 5%).", ""]
    L += ["## 2. Power: how big a planted bias does the harness catch?", "",
          f"Simulated lotteries where {pw_['n_biased_numbers']} numbers are physically favoured: each pick chooses a ball "
          f"with probability proportional to its weight, and those 6 balls weigh (1 + delta). {pw_['n_draws']} draws, "
          f"backtest on draws {pw_['t_start']}+ as in the real holdout. Fraction of simulations in which the bias is detected at p < 0.05:", "",
          "| delta | Audit A01 | Hot (all-time) M1 | Hot M2 | Bayes M1 | Oracle M1 | Oracle M2 | Hot matches/ticket | Oracle matches/ticket | Jackpot odds x (if you knew the 6) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in pw_["results"]:
        p, m = r["power"], r["mean_matches_per_ticket"]
        jr = r["jackpot_prob_ratio_if_boosted_set_known"]
        L.append(f"| {r['delta']} | {p['audit_A01']:.2f} | {p['hot_all_m1']:.2f} | {p['hot_all_m2']:.2f} | {p['bayes_m1']:.2f} | "
                 f"{p['oracle_m1']:.2f} | {p['oracle_m2']:.2f} | {m['hot_all_m2_per_ticket']:.4f} | {m['oracle_m2_per_ticket']:.4f} | "
                 f"{jr:.2f} |")
    L += ["", f"Fair expectation: {pw_['fair_matches_per_ticket']:.4f} matches per ticket. 'Oracle' is told which numbers are "
          "favoured (and their true inclusion probabilities); it is the ceiling for any method. 'Hot' and 'Bayes' must learn "
          "the bias from history, as a real method would.", ""]
    if pw_["results"] and "power_rule" in pw_["results"][0]:
        m = pw_.get("n_confirmatory", 22)
        L += ["## 3. Power under the actual decision rule", "",
              "The single-test columns above are optimistic. The pre-registered rule (section 4.6 plus deviation D2) needs the "
              f"holdout p below Holm's first threshold 0.05/{m} = {0.05 / m:.5f}, development z > 0, z > 0 in both halves of "
              "the holdout, and an actual win over the uniform baseline. Fraction of simulations that pass the whole rule:", "",
              "| delta | Audit A01 (p < 0.05/19) | Hot M1 | Hot M2 | Bayes M1 | Oracle M1 | Oracle M2 | Oracle inclusion prob. (favoured / other) |",
              "|---|---|---|---|---|---|---|---|"]
        for r in pw_["results"]:
            q = r["power_rule"]
            oi = r["oracle_inclusion"]
            L.append(f"| {r['delta']} | {q['audit_A01']:.2f} | {q['hot_all_m1']:.2f} | {q['hot_all_m2']:.2f} | {q['bayes_m1']:.2f} | "
                     f"{q['oracle_m1']:.2f} | {q['oracle_m2']:.2f} | {oi['boosted']:.4f} / {oi['other']:.4f} |")
        mde = {}
        for key in ("audit_A01", "hot_all_m1", "bayes_m1", "oracle_m1"):
            hit = [r["delta"] for r in pw_["results"] if r["power_rule"][key] >= 0.8]
            mde[key] = min(hit) if hit else None
        L += ["", "Smallest planted bias detected in at least 80% of simulations under the full rule: "
              + "; ".join(f"{k.replace('_all', '').replace('_', ' ')}: {('delta = ' + str(v)) if v is not None else 'none in the grid'}"
                          for k, v in mde.items()) + ".", ""]
    return "\n".join(L)


# ---- economics ------------------------------------------------------------------------
def cmd_economics(a) -> None:
    game = load_game(a.game)
    root = Path(a.root)
    ds = dt.load_canonical(a.data)
    last_j = next(j for j in reversed(ds.jackpot_php) if j is not None)
    jackpots = [75e6, 300e6, 700e6, last_j, 1e9, 1.5e9]
    sold = [5e5, 1e6, 2e6, 4e6, 8e6]
    tab = ec.ev_table(game, jackpots, sold)
    share = ec.sharing_signal(ds.draws, ds.winners, seed=PROTOCOL["master_seed"])
    out = {"last_published_jackpot_php": last_j, "last_draw": ds.dates[-1].isoformat(), "table": tab,
           "sharing_signal": share, "run_at_utc": now(), "code_sha256": code_sha256(),
           "assumptions": ["Ticket price PHP 25 (current, inclusive of DST)", "20% tax on any prize share above PHP 10,000",
                           "Pool tiers: PHP 1.5M (5 of 6) and PHP 1.4M (4 of 6) shared among winners, as on the current PCSO page",
                           "Other players' tickets uniform at random (Lucky Pick-like); real players cluster, which only lowers shared-prize values",
                           "Tickets sold per draw unknown: sensitivity range 0.5M-8M"]}
    wjson(root / "02_Research/probability_models/economics.json", out)
    wtext(root / "02_Research/probability_models/ECONOMICS.md", render_econ(out, game))
    log("economics done")


def render_econ(o: dict, game) -> str:
    pmf = game.match_pmf()
    L = ["# Ticket economics: Ultra Lotto 6/58", "", "Generated by `python -m lotto_lab economics`.", "",
         "## Exact odds per ticket", "", "| Matches | Possible draws | Probability | 1 in |", "|---|---|---|---|"]
    for m, c in enumerate(game.match_counts()):
        L.append(f"| {m} | {c:,} | {pmf[m]:.3e} | {1 / pmf[m]:,.1f} |")
    L += ["", f"Total combinations C(58,6) = {game.total_combinations:,}.", "",
          f"## Expected value per PHP {game.ticket_price_php:.0f} ticket", "",
          f"Last published jackpot: PHP {o['last_published_jackpot_php']:,.2f} ({o['last_draw']}).", "",
          "| Jackpot (PHP) | Tickets sold | EV (PHP) | Net per ticket (PHP) | Return per peso |", "|---|---|---|---|---|"]
    for r in o["table"]["rows"]:
        L.append(f"| {r['jackpot_php']:,.0f} | {r['tickets_sold']:,.0f} | {r['ev_php']:.2f} | {r['net_php']:+.2f} | {r['return_per_peso']:.3f} |")
    L += ["", "Upper bound with no prize sharing at all (impossible in practice for the pool tiers):", "",
          "| Jackpot (PHP) | EV (PHP) | Net (PHP) |", "|---|---|---|"]
    for r in o["table"]["no_sharing_upper_bound"]:
        L.append(f"| {r['jackpot_php']:,.0f} | {r['ev_php']:.2f} | {r['net_php']:+.2f} |")
    L += ["", "## Break-even jackpot (EV = ticket price)", "", "| Tickets sold | Jackpot needed (PHP) |", "|---|---|"]
    for b in o["table"]["break_even"]:
        L.append(f"| {b['tickets_sold']:,.0f} | {'never' if b['jackpot_php'] is None else f'{b['jackpot_php']:,.0f}'} |")
    s = o["sharing_signal"]
    L += ["", "## Exploratory: do jackpot-hit draws contain more 'birthday' numbers (1-31)?", "",
          f"Draws with a jackpot winner: {s['n_hit_draws']} of {s['n_draws']}. Mean count of numbers <= 31: "
          f"{s['mean_low_hit']:.2f} in hit draws vs {s['mean_low_all']:.2f} in all draws (fair {s['expected_low_fair']:.2f}). "
          f"Multi-winner draws ({s['n_multi_winner_draws']}): {fmt(s['mean_low_multi_winner'], 2)}. One-sided permutation p = {s['p_one_sided']:.3f}.", "",
          "Exploratory only, not part of the confirmatory family. If players crowd low numbers, a ticket avoiding them "
          "would split a jackpot less often. That raises the payout *if* you win; it never raises the chance of winning.", "",
          "## Assumptions", ""] + [f"- {x}" for x in o["assumptions"]] + [""]
    return "\n".join(L)


# ---- ledger --------------------------------------------------------------------------
def cmd_predict(a) -> None:
    game = load_game(a.game)
    root = Path(a.root)
    ds = dt.load_canonical(a.data)
    target = date.fromisoformat(a.target)
    if target <= ds.dates[-1]:
        sys.exit("target draw must be after the dataset's last draw")
    if datetime.now(timezone.utc) >= lg.draw_cutoff_utc(target):
        sys.exit("too late: the target draw time has passed")
    dev = json.loads(Path(a.dev_run).read_text(encoding="utf-8"))
    sel = select_variants(dev["scores"])
    ver = json.loads((root / "01_Data/DATASET_VERSION.json").read_text(encoding="utf-8"))
    reg = {s.key: s for fam in registry().values() for s in fam}
    path = root / "05_Draw_Records/predictions/ledger.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    if any(e.get("kind") == "prediction" and e.get("target_draw_date") == target.isoformat() for e in lg.read(path)):
        sys.exit(f"the ledger already holds predictions for {target}; predictions are written once and never replaced")
    from .nullsim import rng_for
    from .strategies import make_context
    n_written = 0
    for fam, key in sel.items():
        s = reg[key]
        s.reset()
        full = np.vstack([ds.draws, np.zeros((1, game.k_drawn), dtype=ds.draws.dtype)])
        ctx = make_context(full, ds.n, game, rng_for(PROTOCOL["master_seed"], "ledger", key, target.isoformat()), target.isoformat())
        pi = s.predict(ctx) if s.kind == "marginal" else None
        tk = np.sort(np.asarray(s.tickets(ctx, a.K, pi=pi)), axis=1)
        bt.validate_tickets(tk, game)
        e = lg.prediction_entry(target, key, fam, s.params(), tk.tolist(), None if pi is None else np.round(pi, 6).tolist(),
                                ver["dataset_version"], ds.sha256, ds.dates[-1].isoformat(), code_sha256(),
                                PROTOCOL["master_seed"], f"dev-selected variant ({dev['run_id']})")
        lg.append(path, e)
        n_written += 1
    v = lg.verify(path)
    wtext(root / "05_Draw_Records/predictions/LEDGER.md", render_ledger(path))
    log(f"predict: {n_written} entries for {target}; ledger ok={v['ok']}")


def cmd_score(a) -> None:
    root = Path(a.root)
    path = root / "05_Draw_Records/predictions/ledger.jsonl"
    target = date.fromisoformat(a.target)
    nums = [int(x) for x in a.numbers.split("-")]
    lg.append(path, lg.result_entry(target, nums, a.source, None))
    for e in lg.score_entries(path, target, nums):
        lg.append(path, e)
    wtext(root / "05_Draw_Records/predictions/LEDGER.md", render_ledger(path))
    log(f"score: recorded {target} result; ledger ok={lg.verify(path)['ok']}")


def cmd_verify(a) -> None:
    v = lg.verify(Path(a.root) / "05_Draw_Records/predictions/ledger.jsonl",
                  expected_head=a.expected_head, expected_n=a.expected_n)
    print(json.dumps(v, indent=2))
    sys.exit(0 if v["ok"] else 1)


def render_ledger(path: Path) -> str:
    entries = lg.read(path)
    v = lg.verify(path)
    L = ["# Prospective prediction ledger", "",
         "Generated from `ledger.jsonl` by `python -m lotto_lab predict|score`. The JSONL file is the record; this page is a view.", "",
         f"- Entries: {v['n_entries']}; hash chain intact: **{v['ok']}**; head `{v['head_sha256'][:16]}...`",
         "- Every candidate below has the same jackpot probability as any other valid ticket: 1 in 40,475,358.",
         "- Predictions are written before the draw and never edited. Scores are appended after the official result.", ""]
    by_target: dict[str, list[dict]] = {}
    for e in entries:
        by_target.setdefault(e["target_draw_date"], []).append(e)
    for tdate, es in by_target.items():
        L += [f"## Draw {tdate}", ""]
        res = [e for e in es if e["kind"] == "result"]
        if res:
            L.append(f"Official result: **{'-'.join(f'{n:02d}' for n in res[-1]['numbers_published_order'])}**")
            L.append("")
        L += ["| Seq | Method | Created (UTC) | Tickets | Matches |", "|---|---|---|---|---|"]
        scores = {e["prediction_seq"]: e for e in es if e["kind"] == "score"}
        for e in es:
            if e["kind"] != "prediction":
                continue
            tk = "<br>".join("-".join(f"{n:02d}" for n in t) for t in e["tickets"])
            sc = scores.get(e["seq"])
            L.append(f"| {e['seq']} | {e['method']} | {e['created_at_utc']} | {tk} | "
                     f"{'pending' if not sc else ', '.join(map(str, sc['matches_per_ticket']))} |")
        L.append("")
    return "\n".join(L)


# ---- main ----------------------------------------------------------------------------
def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="lotto_lab", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--game", default="config/ul658.json")
    ap.add_argument("--root", default=".")
    ap.add_argument("--data", default="01_Data/processed/draw_history.csv")
    ap.add_argument("--cache", default=".cache")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("ingest")
    s.add_argument("--raw", required=True)
    s.add_argument("--capture", required=True)
    s = sub.add_parser("audit")
    s.add_argument("--sims", type=int, default=5000)
    s.add_argument("--seed", type=int, default=PROTOCOL["master_seed"])
    s = sub.add_parser("backtest")
    s.add_argument("--phase", choices=["dev", "holdout", "full"], required=True)
    s.add_argument("--B", type=int, default=10000)
    s.add_argument("--dev-run", dest="dev_run")
    s = sub.add_parser("calibrate")
    s.add_argument("--sims", type=int, default=100)
    s.add_argument("--B", type=int, default=1000)
    s.add_argument("--audit-sims", dest="audit_sims", type=int, default=5000)
    s.add_argument("--audit-cal", dest="audit_cal", type=int, default=500)
    s = sub.add_parser("power")
    s.add_argument("--sims", type=int, default=200)
    s.add_argument("--audit-sims", dest="audit_sims", type=int, default=5000)
    sub.add_parser("economics")
    s = sub.add_parser("predict")
    s.add_argument("--target", required=True)
    s.add_argument("--dev-run", dest="dev_run", required=True)
    s.add_argument("--K", type=int, default=5)
    s = sub.add_parser("score")
    s.add_argument("--target", required=True)
    s.add_argument("--numbers", required=True, help="official result in published order, e.g. 05-12-33-41-47-58")
    s.add_argument("--source", default="https://www.pcso.gov.ph/SearchLottoResult.aspx")
    s = sub.add_parser("verify")
    s.add_argument("--expected-head", dest="expected_head", help="head hash recorded externally (e.g. a commit message)")
    s.add_argument("--expected-n", dest="expected_n", type=int, help="entry count recorded with that head")
    a = ap.parse_args(argv)
    {"ingest": cmd_ingest, "audit": cmd_audit, "backtest": cmd_backtest, "calibrate": cmd_calibrate,
     "power": cmd_power, "economics": cmd_economics, "predict": cmd_predict, "score": cmd_score,
     "verify": cmd_verify}[a.cmd](a)


if __name__ == "__main__":
    main()
