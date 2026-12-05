#!/usr/bin/env python3
"""KSR-68 corrective intervention: contextual second-order meta-improver.

The context-free bandit learns one strategy per whole chain.  This intervention
learns which improvement strategy works in which *target context* (composition
available, representation breadth, online/adaptation state).  It is a change to
the method of improving the improver, not a parameter tune.
"""
from __future__ import annotations

import json
import math
import multiprocessing as mp
import statistics
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from scripts.ksr66.core import (
    CLASSES, START_POLICY, make_stream, evaluate, discover, uniform_prior,
    update_prior,
)
from scripts.ksr66.second_order import (
    STRATEGIES, _strategy_prior, _editor_rows, run_first,
)
from cain.decidability.stats import paired

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr68_independent"
SALT = (Path("/tmp/opencode/ksr66.salt").read_text().strip()
        if Path("/tmp/opencode/ksr66.salt").exists() else "ksr68-missing-salt")
SEEDS = list(range(12))
GENS = 8
BUDGET = 16
EDITOR_BUDGET = 6
DEV_N = 120
TEST_N = 200


def context(policy) -> str:
    nb = len(policy.blocks)
    return (f"mix{int('mix' in policy.actions)}"
            f"add{int('add' in policy.actions)}"
            f"blk{0 if nb <= 1 else 1 if nb <= 3 else 2}"
            f"on{int(policy.online_table)}"
            f"route{int(policy.router == 'dynamic')}")


def run_contextual(seed):
    policy = START_POLICY
    prior = uniform_prior()
    parent0 = uniform_prior()
    bandit = {}
    records, editor = [], []
    test = [make_stream((seed, "ctx-test", i), family="A", n=TEST_N, salt=SALT)
            for i in range(2)]
    for g in range(GENS + 1):
        fit = make_stream((seed, "ctx-capfit", g), family="A", n=DEV_N, salt=SALT)
        cap = evaluate(policy, fit, test, "A", seed, table_seed=seed + g)["score"]
        rec = {"seed": seed, "generation": g, "arm": "CONTEXTUAL_SECOND_ORDER",
               "capability": cap, "context": context(policy), "strategy": None,
               "strategy_reward": None, "promoted": None, "promoted_gain": 0.0}
        if g == GENS:
            records.append(rec)
            break
        editor.extend(_editor_rows(seed, g, policy, parent0, prior))
        ctx = context(policy)
        b = bandit.setdefault(ctx, {s: {"n": 0, "mean": 0.0} for s in STRATEGIES})
        total = sum(x["n"] for x in b.values()) + 1

        def ucb(s):
            x = b[s]
            return 1e9 if x["n"] == 0 else x["mean"] + math.sqrt(2 * math.log(total) / x["n"])

        strategy = max(STRATEGIES, key=ucb)
        rank_prior = _strategy_prior(prior, strategy)
        fit = make_stream((seed, "ctx-fit", g), family="A", n=DEV_N, salt=SALT)
        val = [make_stream((seed, "ctx-val", g, 0), family="A", n=DEV_N, salt=SALT)]
        confirm = [make_stream((seed, "ctx-confirm", g, 0), family="A", n=DEV_N, salt=SALT)]
        d = discover(policy, rank_prior, fit, val, "A", seed, BUDGET,
                     confirm_streams=confirm)
        if d["promoted"]:
            policy = d["promoted"]["policy"]
            rec["promoted"] = d["promoted"]["name"]
            rec["promoted_gain"] = d["promoted"]["gain"]
        fit2 = make_stream((seed, "ctx-capfit2", g), family="A", n=DEV_N, salt=SALT)
        after = evaluate(policy, fit2, test, "A", seed, table_seed=seed + g + 1)["score"]
        reward = after - cap
        x = b[strategy]
        x["n"] += 1
        x["mean"] += (reward - x["mean"]) / x["n"]
        rec["strategy"] = strategy
        rec["strategy_reward"] = reward
        rec["evaluations"] = d["evaluations"]
        update_prior(prior, d["rows"])
        records.append(rec)
    return {"seed": seed, "records": records, "editor": editor,
            "contexts": {k: {s: dict(v) for s, v in b.items()}
                         for k, b in bandit.items()}}


def _pmap(fn, items, workers=4):
    ctx = mp.get_context("fork")
    with ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
        return list(ex.map(fn, items))


def _mean_adv(rows):
    return statistics.mean(r["advantage"] for r in rows) if rows else 0.0


def status(st):
    return ("CONFIRMED" if st["mean_diff"] >= 0.05 and st["ci95"][0] > 0 and st["mde80"] <= 0.05
            else "SIGNIFICANT_BELOW_SESOI" if st["p"] < 0.05 and st["mean_diff"] > 0
            else "NEGATIVE" if st["ci95"][1] < 0 and st["mean_diff"] <= -0.05
            else "INFORMATIVE_NULL" if st["ci95"][0] >= -0.05 and st["ci95"][1] <= 0.05
            else "INCONCLUSIVE")


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    first_path = ROOT / "artifacts" / "ksr66" / "ksr66_second_order.json"
    if first_path.exists():
        first = json.loads(first_path.read_text())["first_records"]
    else:
        first = _pmap(run_first, SEEDS)
    contextual = _pmap(run_contextual, SEEDS)
    f_adv = [_mean_adv([e for e in r["editor"] if 4 <= e["generation"] <= 7])
             for r in first]
    c_adv = [_mean_adv([e for e in r["editor"] if 4 <= e["generation"] <= 7])
             for r in contextual]
    st = paired(c_adv, f_adv)
    st["status"] = status(st)
    f_cap = [r["records"][-1]["capability"] for r in first]
    c_cap = [r["records"][-1]["capability"] for r in contextual]
    cap_st = paired(c_cap, f_cap)
    cap_st["status"] = status(cap_st)
    uses = {s: 0 for s in STRATEGIES}
    for r in contextual:
        for rec in r["records"]:
            if rec.get("strategy"):
                uses[rec["strategy"]] += 1
    doc = {
        "schema": "cain42.ksr68.contextual_second_order.v1",
        "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        "design": {"seeds": len(SEEDS), "generations": GENS, "budget": BUDGET,
                   "editor_budget": EDITOR_BUDGET, "context_features":
                   ["has_mix", "has_add", "block_bucket", "online", "router_dynamic"]},
        "first_order_editor": f_adv, "contextual_second_order_editor": c_adv,
        "editor_contrast": st, "capability_contrast": cap_st,
        "strategy_uses": uses, "first_records": first,
        "contextual_records": contextual,
        "wall_clock_s": round(time.time() - t0, 2), "model_calls": 0,
    }
    (OUT / "contextual_second_order.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"editor": {"mean": st["mean_diff"], "ci": st["ci95"],
                                 "mde": st["mde80"], "p": st["p"], "status": st["status"]},
                      "capability": {"mean": cap_st["mean_diff"], "ci": cap_st["ci95"],
                                     "mde": cap_st["mde80"], "p": cap_st["p"],
                                     "status": cap_st["status"]},
                      "strategy_uses": uses, "wall_s": doc["wall_clock_s"]}, indent=1))


if __name__ == "__main__":
    main()
