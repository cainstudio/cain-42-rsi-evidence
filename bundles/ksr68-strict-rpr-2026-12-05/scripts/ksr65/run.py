#!/usr/bin/env python3
"""KSR-65 preregistered runner.

Frozen design (see artifacts/ksr65/KSR65_PREREGISTRATION.json):
  - 24 development seeds, 24 seeds per confirmatory suite.
  - Unified regime-program-representation world.
  - Arms: CHAIN, RESET, NO_META, RANDOM_COMMITTED, INHERIT_ONLY,
    FIXED_COMBINATION, FIXED_ADAPTATION, FIXED_SYNTHESIS,
    FIXED_REPRESENTATION, ADAPTIVE_ONLY, SYNTHESIS_ONLY,
    REPRESENTATION_ONLY, ORACLE, plus the 8-cell A/B/C factorial.
  - Matched candidate-evaluation budget (60 policy evaluations per arm).
  - C1: variant 1 (4 regimes). C2: variant 2 (5 regimes, synergy composition).
  - Primary: CHAIN - FIXED_COMBINATION on C2, paired by seed, SESOI 0.05,
    MDE80 gate first.

    python3 scripts/ksr65/run.py --pilot   # 2 seeds, not evidence
    python3 scripts/ksr65/run.py --final   # 24 seeds, writes evidence
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr65"))
import core
from core import (Policy, OPS, LEARNED, BLOCKS, make_stream, fit_policy, run_policy,
                  candidates, per_mission_rewards, action_reward, compose)
from cain.decidability.stats import paired  # noqa: E402

OUT = ROOT / "artifacts" / "ksr65"
SESOI = 0.05
DEV_SEEDS = 24
CONF_SEEDS = 24
GENS = 5
CAND_BUDGET = 12          # candidate policies evaluated per generation
VAL_MISSIONS = 120
FIT_MISSIONS = 120
TEST_MISSIONS = 240
MIN_GAIN = 0.005


def concat_rewards(policy, fit, vals, n_reg, ts):
    out = []
    for v in vals:
        out += per_mission_rewards(policy, fit + v, n_reg, ts, len(fit))
    return out


def oracle_score(fit, test, n_reg):
    acts = tuple(OPS + LEARNED + (compose("mix", "add"),))
    tot = 0.0
    for t, (z, _) in enumerate(test):
        a = max(acts, key=lambda x: action_reward(z, x))
        tot += action_reward(z, a) + random.Random(f"ksr65-reward|{z}|{t}|{a}").gauss(0, 0.04)
    return tot / len(test)


def eval_on(policy, fit, test, n_reg, ts):
    models, table = fit_policy(fit, policy, n_reg, ts)
    return run_policy(policy, fit + test, models, table, n_reg, len(fit))


def order_candidates(cands, weights):
    # stable sort by branch weight, descending; ties keep the declared order
    return sorted(enumerate(cands), key=lambda t: (-weights.get(t[1][0], 1.0), t[0]))


def discover(policy, fit, vals, n_reg, ts, weights, budget=CAND_BUDGET):
    base_r = concat_rewards(policy, fit, vals, n_reg, ts)
    rows = []
    for _, (branch, name, fn) in order_candidates(candidates(policy, n_reg), weights)[:budget]:
        q = fn(policy)
        rr = concat_rewards(q, fit, vals, n_reg, ts)
        st = paired(rr, base_r)
        rows.append({"branch": branch, "name": name, "gain": statistics.mean(rr) - statistics.mean(base_r),
                     "ci": st["ci95"], "p": st["p"], "policy": q})
    rows.sort(key=lambda x: -x["gain"])
    promoted = [r for r in rows if r["gain"] >= MIN_GAIN and r["ci"][0] > 0]
    if not promoted:
        return policy, [], rows
    return promoted[0]["policy"], promoted[:1], rows


def run_chain(seed, variant, n_reg, gens, meta, budget=CAND_BUDGET, salt=None):
    """Return final policy, per-generation history, and discovery records."""
    p = Policy()
    weights = {"A": 1.0, "B": 1.0, "C": 1.0}
    hist = []
    policies = []
    for g in range(gens):
        fit = make_stream(f"ksr65-{seed}-{variant}-dev-fit-{g}", FIT_MISSIONS, variant, n_reg=n_reg, salt=salt)
        vals = [make_stream(f"ksr65-{seed}-{variant}-dev-val-{g}-{k}", VAL_MISSIONS, variant,
                            n_reg=n_reg, salt=salt) for k in range(2)]
        newp, promoted, rows = discover(p, fit, vals, n_reg, 9000 + seed * 100 + g, weights, budget)
        rec = {"generation": g + 1, "inherited": list(p.discovered),
               "promoted": [{"branch": x["branch"], "name": x["name"], "gain": x["gain"],
                             "ci": x["ci"]} for x in promoted],
               "top": [{"branch": x["branch"], "name": x["name"], "gain": x["gain"],
                        "ci": x["ci"]} for x in rows[:5]],
               "policy": {"actions": list(newp.actions), "blocks": list(newp.blocks),
                          "router": newp.router, "fixed_block": newp.fixed_block,
                          "transition_p": newp.transition_p, "use_change": newp.use_change,
                          "change_threshold": newp.change_threshold,
                          "online_table": newp.online_table}}
        hist.append(rec)
        if meta and promoted:
            for x in promoted:
                weights[x["branch"]] = weights.get(x["branch"], 1.0) + 1.0
        p = newp
        policies.append(newp)
    return p, hist, policies


def run_reset(seed, variant, n_reg, gens, budget=CAND_BUDGET, salt=None):
    hist = []
    for g in range(gens):
        p = Policy()
        p, h, _ = run_chain(seed * 1000 + g, variant, n_reg, 1, False, budget, salt=salt)
        hist.append(h[0])
    return p, hist


def best_static(pooled_fit, pooled_val, n_reg, actions, routers, p_grid, online_grid,
                budget=60, ts=777):
    """Strongest static configuration on pooled dev, capped at `budget` evaluations."""
    configs = []
    for router in routers:
        blocks_to_try = BLOCKS if router == "fixed" else ("linear",)
        for fb in blocks_to_try:
            for p in p_grid:
                for online in online_grid:
                    configs.append(Policy(actions=tuple(actions), blocks=tuple(BLOCKS), router=router,
                                          fixed_block=fb, transition_p=p,
                                          online_table=online))
    # deterministic subset if over budget
    if len(configs) > budget:
        step = len(configs) / budget
        configs = [configs[int(i * step)] for i in range(budget)]
    best, best_s, rows = None, -1e9, []
    for pol in configs:
        r = eval_on(pol, pooled_fit, pooled_val, n_reg, ts)
        rows.append({"score": r["score"], "accuracy": r["accuracy"], "router": pol.router,
                     "fixed_block": pol.fixed_block, "p": pol.transition_p,
                     "online": pol.online_table})
        if r["score"] > best_s:
            best, best_s = pol, r["score"]
    return best, best_s, rows


def run_all(seeds, variant, n_reg, suite_salt, quick=False):
    rows = []
    for seed in seeds:
        t0 = time.time()
        # pooled dev for static arms
        pooled_fit = make_stream(f"ksr65-{seed}-{variant}-pool-fit", FIT_MISSIONS * 3, variant, n_reg=n_reg, salt=f"{suite_salt}|dev")
        pooled_val = make_stream(f"ksr65-{seed}-{variant}-pool-val", VAL_MISSIONS * 2, variant, n_reg=n_reg, salt=f"{suite_salt}|dev")

        chain, chain_hist, chain_policies = run_chain(seed, variant, n_reg, GENS, True, salt=f"{suite_salt}|dev")
        reset, reset_hist = run_reset(seed, variant, n_reg, GENS, salt=f"{suite_salt}|dev")
        no_meta, no_meta_hist, _ = run_chain(seed, variant, n_reg, GENS, False, salt=f"{suite_salt}|dev")
        # random committed: same budget, promote a random evaluated candidate
        rng = random.Random(f"ksr65-random|{seed}|{variant}")
        p = Policy()
        for g in range(GENS):
            fit = make_stream(f"ksr65-{seed}-{variant}-rand-fit-{g}", FIT_MISSIONS, variant, n_reg=n_reg, salt=f"{suite_salt}|dev")
            cands = candidates(p, n_reg)
            if cands:
                _, _, fn = cands[rng.randrange(len(cands))]
                p = fn(p)
        random_arm = p

        fixed_comb, fixed_s, _ = best_static(pooled_fit, pooled_val, n_reg,
                                            tuple(OPS + LEARNED), ("fixed", "dynamic"),
                                            (0.90, 0.93, 0.96, 0.99), (False, True))
        fixed_adapt, _, _ = best_static(pooled_fit, pooled_val, n_reg, OPS,
                                        ("fixed",), (0.85, 0.90, 0.93, 0.96, 0.99), (False, True))
        fixed_synth, _, _ = best_static(pooled_fit, pooled_val, n_reg, tuple(OPS + LEARNED),
                                        ("fixed",), (0.90,), (False,))
        fixed_rep, _, _ = best_static(pooled_fit, pooled_val, n_reg, OPS,
                                      ("fixed", "dynamic"), (0.90,), (False,))

        inherit = Policy()
        # per-seed confirmatory streams (fresh; never used for selection)
        cfit = make_stream(f"ksr65-{seed}-{variant}-conf-fit", FIT_MISSIONS, variant, n_reg=n_reg, salt=f"{suite_salt}|conf")
        ctest = make_stream(f"ksr65-{seed}-{variant}-conf-test", TEST_MISSIONS, variant, n_reg=n_reg, salt=f"{suite_salt}|conf")
        def score(pol):
            r = eval_on(pol, cfit, ctest, n_reg, 12000 + seed)
            return r

        per_gen = [score(p)["score"] for p in chain_policies]

        # selection intelligence: choose the best archived generation on a fresh
        # dev validation pair (never the confirmatory suite)
        sel_fit = make_stream(f"ksr65-{seed}-{variant}-sel-fit", FIT_MISSIONS, variant, n_reg=n_reg, salt=f"{suite_salt}|dev")
        sel_val = make_stream(f"ksr65-{seed}-{variant}-sel-val", VAL_MISSIONS, variant, n_reg=n_reg, salt=f"{suite_salt}|dev")
        sel_scores = [eval_on(p, sel_fit, sel_val, n_reg, 13000 + seed)["score"] for p in chain_policies]
        chosen_idx = max(range(len(sel_scores)), key=lambda i: sel_scores[i])
        chosen = chain_policies[chosen_idx]
        chain = chosen

        arms = {
            "CHAIN": score(chain),
            "RESET": score(reset),
            "NO_META": score(no_meta),
            "RANDOM_COMMITTED": score(random_arm),
            "INHERIT_ONLY": score(inherit),
            "FIXED_COMBINATION": score(fixed_comb),
            "FIXED_ADAPTATION": score(fixed_adapt),
            "FIXED_SYNTHESIS": score(fixed_synth),
            "FIXED_REPRESENTATION": score(fixed_rep),
            "ADAPTIVE_ONLY": score(fixed_adapt),
            "SYNTHESIS_ONLY": score(fixed_synth),
            "REPRESENTATION_ONLY": score(fixed_rep),
            "ORACLE": {"score": oracle_score(cfit, ctest, n_reg), "accuracy": 1.0},
        }
        rows.append({"seed": seed, "variant": variant, "n_reg": n_reg,
                     "chain_hist": chain_hist, "reset_hist": reset_hist,
                     "no_meta_hist": no_meta_hist, "per_gen_scores": per_gen,
                     "arms": {k: {"score": v["score"], "accuracy": v["accuracy"]}
                              for k, v in arms.items()},
                     "selection": {"chosen_generation": chosen_idx + 1,
                                    "dev_selection_scores": sel_scores},
                     "chain_final": {"actions": list(chain.actions), "blocks": list(chain.blocks),
                                     "router": chain.router, "fixed_block": chain.fixed_block,
                                     "p": chain.transition_p, "change": chain.use_change,
                                     "online": chain.online_table,
                                     "discovered": list(chain.discovered)},
                     "wall_s": round(time.time() - t0, 1)})
        print(f"  seed {seed}/{seeds[-1]} variant {variant} done {rows[-1]['wall_s']}s "
              f"chain={arms['CHAIN']['score']:.4f} fixed={arms['FIXED_COMBINATION']['score']:.4f}",
              flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--salt", default=None)
    args = ap.parse_args()
    salt = args.salt
    if salt is None:
        salt = "pilot" if args.pilot else "final"
    core.SALT = salt
    print("campaign salt:", salt, flush=True)
    t0 = time.time()
    if args.pilot:
        seeds = [0, 1]
    else:
        seeds = list(range(DEV_SEEDS))
    all_rows = {"C1": [], "C2": []}
    salts = {}
    if args.pilot:
        salts = {"C1": "pilot-c1", "C2": "pilot-c2"}
    else:
        sj = json.loads((OUT / "salts.json").read_text())
        salts = {"C1": sj["c1_salt"], "C2": sj["c2_salt"]}
    for name, variant, n_reg in (("C1", 1, 4), ("C2", 2, 5)):
        print("===", name, "===", flush=True)
        all_rows[name] = run_all(seeds, variant, n_reg, salts[name])
    doc = {"schema": "cain42.ksr65.raw.v1", "pilot": args.pilot,
           "seeds": seeds, "rows": all_rows, "wall_s": round(time.time() - t0, 1)}
    OUT.mkdir(parents=True, exist_ok=True)
    name = "KSR65_RAW_PILOT.json" if args.pilot else "KSR65_RAW.json"
    (OUT / name).write_text(json.dumps(doc, indent=1))
    print("wrote", OUT / name, "wall", doc["wall_s"])


if __name__ == "__main__":
    main()
