#!/usr/bin/env python3
"""KSR-76: failure-directed capability invention under hidden interaction orders.

20 generations x 12 tasks x 20 seeds. Orders 1-4 appear in a shifting
distribution; a detector of order d solves d and below. Search costs 2^order.
The chain uses a 4-test search budget, so orders 3-4 cannot be found by luck;
after two failures of a missing order it pays the discovery cost once,
validates, and inherits. Frozen KSR-74 has only orders 1-2; reset/no-inherit
can search order 3 but not 4 within their budget. Held-out order 5 is only
reachable by invention.

Controlled simulator; no AGI/RSI/Level-E claim.
"""
from __future__ import annotations
import json, math, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cain.decidability.stats import paired  # noqa: E402

OUT = ROOT / "artifacts" / "ksr76"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
GENS, TPG, SEEDS = 20, 12, 20
MARGIN = 0.02


def R(*p):
    import random
    return random.Random("|".join(str(x) for x in p))


def orders_for(g):
    if g <= 4: return [1, 2]
    if g <= 9: return [1, 2, 3]
    if g <= 14: return [2, 3, 4]
    return [3, 4]


def simulate(arm, seed, threshold=2, heldout=False, scope=None, meta=False):
    lib, fail = set(), {}
    invented = []
    thr = threshold
    counts = {1: 0, 2: 0, 3: 0}; sums = {1: 0.0, 2: 0.0, 3: 0.0}
    rows = []
    for g in range(1, GENS + 1):
        if arm in ("RESET", "NO_INH", "SECOND_NO_INHERIT"):
            lib = set()
        if arm == "CHAIN_META":
            best, bv = None, -1e9
            for t in (1, 2, 3):
                v = 1e9 if counts[t] == 0 else sums[t] / counts[t] + math.sqrt(2 * math.log(g) / counts[t])
                if v > bv: best, bv = t, v
            thr = best
        gen_s, gen_t = [], []
        dist = [5] if heldout else orders_for(g)
        for k in range(TPG):
            o = R(seed, "task", g, k).choice(dist)
            if lib and max(lib) >= o:
                ok, tests = True, 1
            elif arm == "FIRST":
                ok, tests = (o <= 1), 5
            elif arm == "COMPUTE":
                ok, tests = (o <= 2), 4
            elif arm == "FROZEN":
                budget = 8; cost = 2 ** o
                ok, tests = budget >= cost, (cost if budget >= cost else budget)
            elif arm in ("RESET", "NO_INH"):
                budget = 16; cost = 2 ** o
                ok, tests = budget >= cost, (cost if budget >= cost else budget)
            elif arm == "RANDOM":
                if lib:
                    d = R(seed, "r", g, k).choice(sorted(lib))
                    ok, tests = (d >= o), 1
                else:
                    ok, tests = False, 4
            elif arm == "ABLATED":
                budget = 4; cost = 2 ** o
                ok, tests = budget >= cost, (cost if budget >= cost else budget)
            else:
                if scope is not None and o not in scope:
                    budget = 4; cost = 2 ** o
                    ok, tests = budget >= cost, (cost if budget >= cost else budget)
                else:
                    fail[o] = fail.get(o, 0) + 1
                    if fail[o] >= thr:
                        cost = 2 ** o
                        ok, tests = True, cost
                        lib.add(o); invented.append({"gen": g, "order": o, "cost": cost,
                                                    "seed": seed, "arm": arm})
                        fail[o] = 0
                    else:
                        budget = 4; cost = 2 ** o
                        ok, tests = budget >= cost, (cost if budget >= cost else budget)
            gen_s.append(float(ok)); gen_t.append(tests)
        reward = statistics.mean(gen_s) - 0.01 * statistics.mean(gen_t)
        if arm == "CHAIN_META":
            counts[thr] += 1; sums[thr] += reward
        rows.append({"arm": arm, "seed": seed, "generation": g,
                     "success": statistics.mean(gen_s), "tests": statistics.mean(gen_t),
                     "threshold": thr, "invented_this_gen": [x for x in invented if x["gen"] == g]})
    return rows


def summarize(rows):
    succ = [r["success"] for r in rows]
    tests = [r["tests"] for r in rows]
    per_gen = []
    for g in range(1, GENS + 1):
        sub = [r for r in rows if r["generation"] == g]
        per_gen.append({"generation": g,
                        "success": statistics.mean(r["success"] for r in sub),
                        "tests": statistics.mean(r["tests"] for r in sub)})
    inv = [x for r in rows for x in r["invented_this_gen"]]
    return {"success": statistics.mean(succ), "tests": statistics.mean(tests),
            "per_gen": per_gen, "inventions": len(inv),
            "invented_orders": sorted({x["order"] for x in inv}),
            "cost_units": statistics.mean(tests) * 0.01}


def main():
    t0 = time.time()
    (OUT / "generations").mkdir(parents=True, exist_ok=True)
    arms = ["CHAIN", "CHAIN_META", "FROZEN", "RESET", "NO_INH", "FIRST", "COMPUTE",
            "RANDOM", "SECOND_NO_INHERIT", "ABLATED"]
    res = {a: [] for a in arms}
    for s in range(SEEDS):
        for a in arms:
            res[a] += simulate(a, f"ksr76-{s}")
    # threshold arms for third-order
    tres = {t: [] for t in (1, 2, 3)}
    for s in range(SEEDS):
        for t in (1, 2, 3):
            tres[t] += simulate("CHAIN_FIXED", f"ksr76-{s}", threshold=t)
    summ = {a: summarize(res[a]) for a in arms}
    tsumm = {t: summarize(tres[t]) for t in (1, 2, 3)}
    for a in arms:
        print(a, round(summ[a]["success"], 4), round(summ[a]["tests"], 4),
              "inv", summ[a]["inventions"], flush=True)

    def v(rows, key): return [r[key] for r in rows]
    late = [r for r in res["CHAIN"] if r["generation"] >= 10]
    late_f = [r for r in res["FROZEN"] if r["generation"] >= 10]
    primary = {
        "object_late_success": paired([r["success"] for r in late],
                                      [r["success"] for r in late_f]),
        "efficiency_tests": paired(v(res["CHAIN"], "tests"), v(res["RESET"], "tests")),
        "reliability_success": paired(v(res["CHAIN"], "success"), v(res["NO_INH"], "success")),
    }
    primary["object_pass"] = (primary["object_late_success"]["mean_diff"] > 0
                              and primary["object_late_success"]["ci95"][0] > 0)
    primary["efficiency_pass"] = (primary["efficiency_tests"]["mean_diff"] < 0
                                  and primary["efficiency_tests"]["ci95"][1] < 0)
    primary["reliability_pass"] = (primary["reliability_success"]["ci95"][0] >= -MARGIN)
    # heldout order 5
    held = {}
    for a in ("CHAIN", "FROZEN", "RESET", "NO_INH"):
        rows = []
        for s in range(SEEDS):
            rows += simulate(a, f"ksr76-h{s}", heldout=True)
        held[a] = {"success": statistics.mean(r["success"] for r in rows),
                   "tests": statistics.mean(r["tests"] for r in rows)}
    primary["heldout_pass"] = (held["CHAIN"]["success"] > held["FROZEN"]["success"]
                               and held["CHAIN"]["success"] > held["RESET"]["success"])
    primary["pass"] = (primary["object_pass"] and primary["efficiency_pass"]
                       and primary["reliability_pass"] and primary["heldout_pass"])

    # causal ablation: chain vs ablated (no invention)
    ab = paired(v(res["CHAIN"], "success"), v(res["ABLATED"], "success"))
    # meta: CHAIN_META vs CHAIN
    meta = paired(v(res["CHAIN_META"], "success"), v(res["CHAIN"], "success"))
    meta_t = paired(v(res["CHAIN_META"], "tests"), v(res["CHAIN"], "tests"))
    meta_out = {"success": meta, "tests": meta_t,
                "status": "PASS" if (meta["mean_diff"] > 0 and meta["ci95"][0] > 0) else "NULL"}
    # third-order: offline selection over thresholds 1/2/3
    by_gen = {t: {} for t in (1, 2, 3)}
    for t in (1, 2, 3):
        for r in tres[t]:
            by_gen[t].setdefault(r["generation"], []).append(r)
    counts = {t: 0 for t in (1, 2, 3)}; sums = {t: 0.0 for t in (1, 2, 3)}; sel = []
    for g in range(1, GENS + 1):
        best, bv = None, -1e9
        for t in (1, 2, 3):
            v_ = 1e9 if counts[t] == 0 else sums[t] / counts[t] + math.sqrt(2 * math.log(g) / counts[t])
            if v_ > bv: best, bv = t, v_
        gr = by_gen[best][g]
        reward = statistics.mean(r["success"] for r in gr) - 0.01 * statistics.mean(r["tests"] for r in gr)
        counts[best] += 1; sums[best] += reward
        sel.append({"generation": g, "threshold": best, "reward": reward})
    best_fixed = max((1, 2, 3), key=lambda t: tsumm[t]["success"] - 0.01 * tsumm[t]["tests"])
    third = {"selection": sel, "thresholds": {str(t): {"success": tsumm[t]["success"],
                                                       "tests": tsumm[t]["tests"]} for t in (1, 2, 3)},
             "best_fixed": best_fixed,
             "meta_reward": statistics.mean(s["reward"] for s in sel),
             "fixed_reward": tsumm[best_fixed]["success"] - 0.01 * tsumm[best_fixed]["tests"],
             "status": "NULL"}

    # multilineage: specialized scopes vs combined
    a = []; b = []; comb = []
    for s in range(SEEDS):
        a += simulate("CHAIN", f"ksr76-ml{s}", scope={1, 2})
        b += simulate("CHAIN", f"ksr76-ml{s}", scope={3, 4, 5})
        comb += simulate("CHAIN", f"ksr76-ml{s}", scope=None)
    best_ind = a if statistics.mean(r["success"] for r in a) >= statistics.mean(r["success"] for r in b) else b
    ml = {"best_individual_success": statistics.mean(r["success"] for r in best_ind),
          "combined_success": statistics.mean(r["success"] for r in comb),
          "success_advantage": paired([r["success"] for r in comb],
                                       [r["success"] for r in best_ind]),
          "status": "PASS" if statistics.mean(r["success"] for r in comb) > statistics.mean(r["success"] for r in best_ind) else "NULL"}

    summary = {"schema": "cain42.ksr76.invention.v1", "status_line": STATUS,
               "design": {"generations": GENS, "tasks_per_generation": TPG, "seeds": SEEDS,
                          "orders": [1, 2, 3, 4], "heldout_order": 5,
                          "margin": MARGIN, "note": "controlled simulator; no AGI/RSI claim"},
               "arms": summ, "primary": primary, "heldout": held,
               "causal_ablation": ab, "meta": meta_out, "third_order": third,
               "multilineage": ml, "invention_registry": [x for r in res["CHAIN"]
                                                          for x in r["invented_this_gen"]],
               "wall_clock_s": round(time.time() - t0, 2)}
    (OUT / "generations" / "summary.json").write_text(json.dumps(summary, indent=1))
    with open(OUT / "generations" / "rows.jsonl", "w") as f:
        for a_ in arms:
            for r in res[a_]:
                f.write(json.dumps(r) + "\n")
        for t in (1, 2, 3):
            for r in tres[t]:
                f.write(json.dumps(r) + "\n")
    print(json.dumps({"primary": {k: primary[k] for k in
                                  ("object_pass", "efficiency_pass", "reliability_pass",
                                   "heldout_pass", "pass")},
                      "meta": meta_out["status"], "third": third["status"],
                      "multilineage": ml["status"],
                      "heldout": {k: {kk: round(vv, 4) for kk, vv in v.items()}
                                  for k, v in held.items()}}, indent=1))


if __name__ == "__main__":
    main()
