#!/usr/bin/env python3
"""KSR-68 corrective R3: negative-transfer ablation on fresh held-out seeds.

First attempt (receiver-side positive selection) was worse than full inheritance.
This attempt starts from the full successor and removes only mechanisms whose
removal improves the receiver's development score.  Fresh seeds are used.
"""
from __future__ import annotations

import json
import multiprocessing as mp
import random
import statistics
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from scripts.ksr66.core import START_POLICY, make_stream, evaluate, run_chain, ArmConfig
from scripts.ksr66.run import pol_dict, pol_from
from scripts.ksr68.transfer import mechanisms, apply, score, dev_gain
from cain.decidability.stats import paired

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr68_independent"
SALT = (Path("/tmp/opencode/ksr66.salt").read_text().strip()
        if Path("/tmp/opencode/ksr66.salt").exists() else "ksr68-missing-salt")
SEEDS = list(range(20, 28))
DEV_N = 120
TEST_N = 200


def make_source(seed):
    r = run_chain(seed, "A", 5, 16, ArmConfig("FRESH_SOURCE"), salt=SALT,
                  dev_n=DEV_N, test_n=TEST_N)
    return {"seed": seed, "final_policy": pol_dict(r["policy"])}


def ablate(full, family, seed, threshold=0.0, random_drop=False):
    p = full
    ms = mechanisms(full)
    removed, kept = [], []
    rng = random.Random(f"ablate|{seed}|{family}")
    order = ms[:]
    rng.shuffle(order)
    for m in order:
        if random_drop:
            p2 = p
            # Removing a mechanism is represented by rebuilding from START plus
            # all currently kept mechanisms except m.
            p2 = START_POLICY
            for k in kept:
                p2 = apply(p2, k)
            g = score(p2, family, seed, "rand-drop") - score(p, family, seed, "rand-cur")
        else:
            # Evaluate the loss from removing m: start from p, rebuild without m.
            p2 = START_POLICY
            for k in mechanisms(p):
                if k != m:
                    p2 = apply(p2, k)
            g = score(p2, family, seed, "drop") - score(p, family, seed, "cur")
        if random_drop:
            do_drop = rng.random() < 0.5
        else:
            do_drop = g > threshold  # removal improves the receiver
        if do_drop:
            p = START_POLICY
            for k in mechanisms(full):
                if k != m and k not in removed:
                    p = apply(p, k)
            removed.append(m)
        else:
            kept.append(m)
    return p, removed, kept


def main():
    ctx = mp.get_context("fork")
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
        sources = list(ex.map(make_source, SEEDS))
    rows = []
    for src in sources:
        seed = src["seed"]
        full = pol_from(src["final_policy"])
        for fam in ("B", "C"):
            base = score(START_POLICY, fam, seed, f"ab-base-{fam}")
            full_score = score(full, fam, seed, f"ab-full-{fam}")
            ab, removed, kept = ablate(full, fam, seed, threshold=0.0)
            ab_score = score(ab, fam, seed, f"ab-greedy-{fam}")
            rnd, rremoved, rkept = ablate(full, fam, seed, random_drop=True)
            rnd_score = score(rnd, fam, seed, f"ab-random-{fam}")
            # Conservative quarantine: only remove strongly negative contributors.
            cons, cremoved, ckept = ablate(full, fam, seed, threshold=0.02)
            cons_score = score(cons, fam, seed, f"ab-cons-{fam}")
            rows.append({"seed": seed, "family": fam, "NO_INHERITANCE": base,
                         "FULL_INHERITANCE": full_score,
                         "GREEDY_ABLATION": ab_score,
                         "CONSERVATIVE_ABLATION": cons_score,
                         "RANDOM_ABLATION": rnd_score,
                         "removed_greedy": len(removed),
                         "removed_conservative": len(cremoved),
                         "full_harm": full_score < base})
    def col(k):
        return [r[k] for r in rows]
    contrasts = {}
    for k in ("GREEDY_ABLATION", "CONSERVATIVE_ABLATION", "RANDOM_ABLATION"):
        st = paired(col(k), col("FULL_INHERITANCE"))
        contrasts[f"{k}_vs_FULL"] = {
            "n": st["n"], "mean_diff": st["mean_diff"], "ci95": st["ci95"],
            "mde80": st["mde80"], "p": st["p"],
            "status": ("CONFIRMED" if st["mean_diff"] >= 0.05 and st["ci95"][0] > 0
                       and st["mde80"] <= 0.05 else
                       "SIGNIFICANT_BELOW_SESOI" if st["p"] < 0.05 and st["mean_diff"] > 0
                       else "NEGATIVE" if st["ci95"][1] < 0 and st["mean_diff"] <= -0.05
                       else "INFORMATIVE_NULL" if st["ci95"][0] >= -0.05 and st["ci95"][1] <= 0.05
                       else "INCONCLUSIVE")}
    doc = {"schema": "cain42.ksr68.transfer_ablation.v1",
           "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
           "design": {"fresh_seeds": SEEDS, "families": ["B", "C"]},
           "rows": rows, "contrasts": contrasts,
           "full_harm_rate": sum(r["full_harm"] for r in rows) / len(rows)}
    (OUT / "transfer_ablation.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"contrasts": contrasts, "full_harm_rate": doc["full_harm_rate"]}, indent=1))


if __name__ == "__main__":
    main()
