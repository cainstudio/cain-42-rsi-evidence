#!/usr/bin/env python3
"""KSR-75: 20-generation recursive compounding experiment on the KSR-74 world.

The chain inherits detectors, learns the periodic shift schedule, predicts the
next shift, pre-audits at the predicted generation, and selects its audit
budget from past-generation reward. Controls: frozen KSR-74 adaptive, proactive
audit, no inheritance, reset, first-order, compute-matched, random inheritance.
Third-order: offline selection between the frozen and evolved selectors.
Multilineage: two specialized lineages vs exchange; held-out families 40-59.

Controlled simulator; no empirical learning or AGI claim.
"""
from __future__ import annotations
import json, math, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr74"))
from cain.ksr74.run import features_for, task, search_cost, first_ok  # noqa: E402
from cain.decidability.stats import paired  # noqa: E402

OUT = ROOT / "artifacts" / "ksr75"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
GENS, TPG, SEEDS, FAM = 20, 10, 20, 40
BUDGET = 10
MARGIN = 0.02
P_GRID = (4, 8, 12, 24)


def R(*p):
    import random
    return random.Random("|".join(str(x) for x in p))


def ucb_choice(counts, sums, g):
    best, bv = None, -1e9
    for p in P_GRID:
        if counts[p] == 0:
            v = 1e9
        else:
            v = sums[p] / counts[p] + math.sqrt(2 * math.log(g) / counts[p])
        if v > bv:
            best, bv = p, v
    return best


def simulate(arm, seed, scope=None):
    lib, shift_gens, period = {}, [], None
    p = 8
    stable = 0
    counts = {q: 0 for q in P_GRID}
    sums = {q: 0.0 for q in P_GRID}
    rows = []
    for g in range(1, GENS + 1):
        if arm == "RESET":
            lib = {}
        pred = (period is not None and shift_gens and g > shift_gens[-1]
                and (g - shift_gens[-1]) % period == 0)
        if arm == "CHAIN":
            pp = 24 if pred else ucb_choice(counts, sums, g)
        elif arm == "FROZEN":
            pp = p
        elif arm == "AUDIT":
            pp = 24
        elif arm == "RESET":
            pp = 24
        elif arm == "SECOND_NO_INHERIT":
            pp = 24 if pred else ucb_choice(counts, sums, g)
        else:
            pp = 0
        overhead = 0
        shifted = False
        if pp:
            for i in range(pp):
                fam = R(seed, "probe", g, i).randrange(FAM)
                if fam in lib and lib[fam] != features_for(fam, g):
                    shifted = True
                overhead += 1
            if shifted:
                shift_gens.append(g)
                if len(shift_gens) >= 2:
                    period = shift_gens[-1] - shift_gens[-2]
                for fam in list(lib):
                    lib[fam] = features_for(fam, g)
                    overhead += 1
                stable = 0
                if arm == "FROZEN":
                    p = min(24, p + 8)
            else:
                stable += 1
                if arm == "FROZEN" and stable >= 3:
                    p = max(8, p - 4)
        gen_s, gen_t = [], []
        for k in range(TPG):
            t = task(seed, g, k)
            fam, tf = t["family"], t["true_features"]
            if arm in ("NO_INH",):
                ok, tests = True, search_cost(tf)
            elif arm == "FIRST":
                ok, tests = first_ok(tf), 5
            elif arm == "COMPUTE":
                ok, tests = all(x < 3 for x in tf), 3
            elif arm == "RANDOM":
                if lib:
                    f = R(seed, "rand", g, k).choice(list(lib))
                    ok, tests = lib[f] == tf, 1
                    if not ok:
                        ok, tests = all(x < BUDGET for x in tf), search_cost(tf)
                        if ok:
                            lib[fam] = tf
                else:
                    ok, tests = all(x < BUDGET for x in tf), search_cost(tf)
                    if ok:
                        lib[fam] = tf
            else:
                if arm == "SECOND_NO_INHERIT" and g > 1:
                    lib = {}
                if fam in lib:
                    ok, tests = lib[fam] == tf, 1
                    if not ok:
                        lib[fam] = tf
                        tests = 2
                else:
                    ok, tests = all(x < BUDGET for x in tf), search_cost(tf)
                    if ok and (scope is None or fam in scope):
                        lib[fam] = tf
            gen_s.append(float(ok)); gen_t.append(tests + overhead / TPG)
        reward = statistics.mean(gen_s) - 0.01 * statistics.mean(gen_t)
        if arm == "CHAIN":
            counts[pp] += 1; sums[pp] += reward
        rows.append({"arm": arm, "seed": seed, "generation": g,
                     "success": statistics.mean(gen_s), "tests": statistics.mean(gen_t),
                     "probe": pp, "predicted_shift": bool(pred), "shift": shifted,
                     "period": period, "reward": reward})
    return rows


def summarize(rows):
    tests = [r["tests"] for r in rows]
    succ = [r["success"] for r in rows]
    per_gen = []
    for g in range(1, GENS + 1):
        sub = [r for r in rows if r["generation"] == g]
        per_gen.append({"generation": g,
                        "success": statistics.mean(r["success"] for r in sub),
                        "tests": statistics.mean(r["tests"] for r in sub)})
    # slope of tests over generations, per seed
    slopes = []
    for s in sorted({r["seed"] for r in rows}):
        ys = [r["tests"] for r in rows if r["seed"] == s]
        xs = list(range(len(ys)))
        mx, my = statistics.mean(xs), statistics.mean(ys)
        den = sum((x - mx) ** 2 for x in xs)
        slopes.append(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den)
    return {"success": statistics.mean(succ), "tests": statistics.mean(tests),
            "per_gen": per_gen, "test_slope": statistics.mean(slopes),
            "slope_ci": paired(slopes, [0.0] * len(slopes))["ci95"],
            "failed_tasks": sum(1 for r in rows if r["success"] < 1.0)}


def main():
    t0 = time.time()
    (OUT / "generations").mkdir(parents=True, exist_ok=True)
    arms = ["CHAIN", "FROZEN", "AUDIT", "NO_INH", "RESET", "FIRST", "COMPUTE",
            "RANDOM", "SECOND_NO_INHERIT"]
    res = {a: [] for a in arms}
    for s in range(SEEDS):
        for a in arms:
            res[a] += simulate(a, f"ksr75-{s}")
    summ = {a: summarize(res[a]) for a in arms}
    for a in arms:
        print(a, round(summ[a]["success"], 4), round(summ[a]["tests"], 4),
              "slope", round(summ[a]["test_slope"], 5), flush=True)

    def vec(a, key): return [r[key] for r in res[a]]
    def pair(a, b, key):
        return paired(vec(a, key), vec(b, key))
    primary = {
        "chain_vs_noinh_success": pair("CHAIN", "NO_INH", "success"),
        "chain_vs_frozen_tests": pair("CHAIN", "FROZEN", "tests"),
        "chain_vs_frozen_success": pair("CHAIN", "FROZEN", "success"),
        "chain_vs_noinh_tests": pair("CHAIN", "NO_INH", "tests"),
        "chain_slope": summ["CHAIN"]["test_slope"],
        "chain_slope_ci": summ["CHAIN"]["slope_ci"],
    }
    primary["non_inferior"] = primary["chain_vs_noinh_success"]["ci95"][0] >= -MARGIN
    primary["cost_better_than_frozen"] = (primary["chain_vs_frozen_tests"]["mean_diff"] < 0
                                          and primary["chain_vs_frozen_tests"]["ci95"][1] < 0)
    primary["compounding_slope"] = (primary["chain_slope"] < 0
                                    and primary["chain_slope_ci"][1] < 0)
    primary["pass"] = (primary["non_inferior"] and primary["cost_better_than_frozen"]
                       and primary["compounding_slope"])

    # third-order: offline selection between FROZEN and CHAIN per generation
    by_gen = {a: {} for a in ("FROZEN", "CHAIN")}
    for a in ("FROZEN", "CHAIN"):
        for r in res[a]:
            by_gen[a].setdefault(r["generation"], []).append(r)
    counts = {"FROZEN": 0, "CHAIN": 0}; sums = {"FROZEN": 0.0, "CHAIN": 0.0}; chosen = []
    for g in range(1, GENS + 1):
        best, bv = None, -1e9
        for a in ("FROZEN", "CHAIN"):
            v = 1e9 if counts[a] == 0 else sums[a] / counts[a] + math.sqrt(2 * math.log(g) / counts[a])
            if v > bv: best, bv = a, v
        gr = by_gen[best][g]
        reward = statistics.mean(r["success"] for r in gr) - 0.01 * statistics.mean(r["tests"] for r in gr)
        counts[best] += 1; sums[best] += reward
        chosen.append({"generation": g, "arm": best, "reward": reward})
    best_fixed = max(("FROZEN", "CHAIN"), key=lambda a: summ[a]["success"] - 0.01 * summ[a]["tests"])
    meta_reward = statistics.mean(c["reward"] for c in chosen)
    fixed_reward = summ[best_fixed]["success"] - 0.01 * summ[best_fixed]["tests"]
    third = {"selection": chosen, "best_fixed": best_fixed,
             "meta_reward": meta_reward, "fixed_reward": fixed_reward,
             "status": "PASS" if meta_reward > fixed_reward + 1e-12 else "NULL"}

    # multilineage: specialized scopes vs exchange
    A = set(range(0, 20)); B = set(range(20, 40))
    a_rows = simulate("CHAIN", "ksr75-ml", scope=A)
    b_rows = simulate("CHAIN", "ksr75-ml", scope=B)
    best_ind = a_rows if statistics.mean(r["tests"] for r in a_rows) <= statistics.mean(r["tests"] for r in b_rows) else b_rows
    ex_rows = simulate("CHAIN", "ksr75-ml", scope=None)
    ml_adv = paired([r["tests"] for r in ex_rows], [r["tests"] for r in best_ind])
    ml_suc = paired([r["success"] for r in ex_rows], [r["success"] for r in best_ind])
    ml = {"best_individual_tests": statistics.mean(r["tests"] for r in best_ind),
          "exchange_tests": statistics.mean(r["tests"] for r in ex_rows),
          "tests_advantage": ml_adv, "success_advantage": ml_suc,
          "status": "PASS" if (ml_adv["mean_diff"] < 0 and ml_adv["ci95"][1] < 0
                                and ml_suc["mean_diff"] >= -MARGIN) else "NULL"}

    # held-out families 40-59: new task instances; the policy receives no library
    def heldout(arm):
        rows = []
        for s in range(SEEDS):
            lib = {}
            for k in range(TPG):
                tf = features_for(40 + (s * TPG + k) % 20, 1)
                if arm == "NO_INH":
                    ok, tests = True, search_cost(tf)
                else:
                    ok, tests = all(x < BUDGET for x in tf), search_cost(tf)
                rows.append({"success": float(ok), "tests": tests})
        return {"success": statistics.mean(r["success"] for r in rows),
                "tests": statistics.mean(r["tests"] for r in rows)}
    held = {"chain": heldout("CHAIN"), "no_inh": heldout("NO_INH"),
            "status": "NOT_ESTABLISHED"}

    summary = {"schema": "cain42.ksr75.generational.v1", "status_line": STATUS,
               "design": {"generations": GENS, "tasks_per_generation": TPG,
                          "seeds": SEEDS, "families": FAM, "margin": MARGIN,
                          "arms": arms, "note": "controlled simulator on the KSR-74 world"},
               "arms": summ, "primary": primary, "third_order": third,
               "multilineage": ml, "heldout": held,
               "wall_clock_s": round(time.time() - t0, 2)}
    (OUT / "generations" / "summary.json").write_text(json.dumps(summary, indent=1))
    with open(OUT / "generations" / "rows.jsonl", "w") as f:
        for a in arms:
            for r in res[a]:
                f.write(json.dumps(r) + "\n")
    print(json.dumps({"primary": {k: primary[k] for k in
                                  ("non_inferior", "cost_better_than_frozen",
                                   "compounding_slope", "pass")},
                      "third": third["status"], "multilineage": ml["status"],
                      "heldout": held["status"]}, indent=1))


if __name__ == "__main__":
    main()
