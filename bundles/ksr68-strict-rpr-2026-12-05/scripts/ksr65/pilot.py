#!/usr/bin/env python3
"""KSR-65 pilot: greedy mechanism discovery on the unified world."""
from __future__ import annotations
import statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr65"))
from core import (Policy, make_stream, fit_policy, run_policy, candidates,
                  per_mission_rewards)
from cain.decidability.stats import paired


def evaluate(policy, fit_stream, eval_stream, n_reg, table_seed):
    stream = fit_stream + eval_stream
    models, table = fit_policy(fit_stream, policy, n_reg, table_seed)
    return run_policy(policy, stream, models, table, n_reg, fit_len=len(fit_stream))


def discover(base, fit_stream, val_stream, n_reg, table_seed, top_k=1):
    stream = fit_stream + val_stream
    fl = len(fit_stream)
    base_r = per_mission_rewards(base, stream, n_reg, table_seed, fit_len=fl)
    rows = []
    for branch, name, fn in candidates(base, n_reg):
        p = fn(base)
        r = per_mission_rewards(p, stream, n_reg, table_seed, fit_len=fl)
        st = paired(r, base_r)
        rows.append({"branch": branch, "name": name, "gain": statistics.mean(r) - statistics.mean(base_r),
                     "ci": st["ci95"], "p": st["p"], "policy": p})
    rows.sort(key=lambda x: -x["gain"])
    promoted = []
    for row in rows:
        if len(promoted) >= top_k:
            break
        if row["gain"] >= 0.005 and row["ci"][0] > 0:
            promoted.append(row)
    if not promoted:
        return base, []
    p = base
    for row in promoted:
        p = row["policy"]
    return p, promoted


def main():
    t0 = time.time()
    for variant, n_reg in ((1, 4), (2, 5)):
        print("=== variant", variant, "regimes", n_reg)
        for seed in range(3):
            fit = make_stream(f"pilot-fit-{seed}", 180, variant, n_reg=n_reg)
            val = make_stream(f"pilot-val-{seed}", 180, variant, n_reg=n_reg)
            test = make_stream(f"pilot-test-{seed}", 240, variant, n_reg=n_reg)
            p = Policy()
            print(" seed", seed)
            for g in range(7):
                r = evaluate(p, fit, test, n_reg, 100 + g)
                stream = fit + val
                fl = len(fit)
                base_r = per_mission_rewards(p, stream, n_reg, 100 + g, fit_len=fl)
                rows = []
                for br, name, fn in candidates(p, n_reg):
                    q = fn(p)
                    rr = per_mission_rewards(q, stream, n_reg, 100 + g, fit_len=fl)
                    st = paired(rr, base_r)
                    rows.append((statistics.mean(rr) - statistics.mean(base_r), st["ci95"][0], name, br))
                rows.sort(reverse=True)
                print("  g", g, "test", round(r["score"], 4), "acc", round(r["accuracy"], 3),
                      "acts", len(p.actions), "top", [(round(a, 4), round(b, 4), c) for a, b, c, _ in rows[:3]])
                p, prom = discover(p, fit, val, n_reg, 100 + g, top_k=1)
                if prom:
                    print("    PROMOTED", [(x["name"], round(x["gain"], 4)) for x in prom])
    print("wall", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
