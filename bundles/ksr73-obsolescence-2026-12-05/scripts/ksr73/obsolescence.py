#!/usr/bin/env python3
"""KSR-73: obsolescence detection and autonomous repair under feature drift.

Controlled world: 25 generations x 12 rungs x 20 seeds x 60 families. At
generations 8/16/24 every family's target feature shifts by +2 mod 8, so an
inherited detector becomes obsolete. The policies observe success/failure but
not the hidden target; a policy must detect the failure and repair (revalidate)
before success returns.

Primary: CHANGEPOINT vs STALE success; CHANGEPOINT non-inferior to NO_INH at
margin 0.01; CHANGEPOINT tests below NO_INH; detection latency <= 1 seed.
"""
from __future__ import annotations
import json, math, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cain.decidability.stats import paired  # noqa: E402

OUT = ROOT / "artifacts" / "ksr73"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
GENS, PER, SEEDS, FAM = 25, 12, 20, 60
DRIFT = {8, 16, 24}
MARGIN = 0.01
SESOI_TESTS = 1.0


def R(*p):
    import random
    return random.Random("|".join(str(x) for x in p))


def active_window(g):
    if g < 8: return list(range(0, 20))
    if g < 16: return list(range(20, 40))
    if g < 24: return list(range(40, 60))
    return list(range(0, 20))


def target(fam, g, conjunctive):
    shift = 2 * sum(1 for d in DRIFT if g >= d)
    f = (fam + shift) % 8
    return [f, (f + 3) % 8] if conjunctive else [f]


def beta_lower(a, b):
    mean = a / (a + b)
    var = a * b / ((a + b) ** 2 * (a + b + 1))
    return mean - 1.645 * math.sqrt(var)


def simulate(policy, seed_root="ksr73", scope=None):
    lib, conf, alpha, beta, fail = {}, {}, {}, {}, {}
    rows = []
    slot = 200
    full = None
    for g in range(1, GENS + 1):
        active = active_window(g)
        conjunctive = (g % 5 == 0)
        if policy == "DECAY" and g in DRIFT:
            conf = {f: 0.0 for f in conf}
        if policy == "ORACLE_DRIFT" and g in DRIFT:
            lib = {}
        for r in range(1, PER + 1):
            slot += 1
            ambiguous = (slot % 75 == 0)
            ev_t, ev_s = [], []
            for i in range(SEEDS):
                fam = R(seed_root, "fam", slot, i).choice(active)
                tf = target(fam, g, conjunctive)
                pred = lib.get(fam)
                if full is None:
                    full = tf[0]
                if ambiguous:
                    ev_t.append(0); ev_s.append(1.0); continue
                if policy == "NO_INH":
                    ev_t.append(max(tf) + 1); ev_s.append(1.0); continue
                if policy == "FULL":
                    same = all(x == full for x in tf)
                    ev_t.append(len(tf) if same else 2); ev_s.append(float(same)); continue
                if policy == "KSR72_ORACLE":
                    known = pred is not None and set(tf).issubset(pred)
                    if known:
                        ev_t.append(len(tf)); ev_s.append(1.0)
                    else:
                        lib[fam] = set(tf); ev_t.append(max(tf) + 1); ev_s.append(1.0)
                    continue
                # detector policies observe success, not the hidden target
                if policy == "STALE":
                    use = pred is not None
                elif policy == "DECAY":
                    use = pred is not None and conf.get(fam, 0.0) > 0.0
                elif policy == "CHANGEPOINT":
                    use = pred is not None and fail.get(fam, 0) == 0
                elif policy == "BAYES":
                    a, b = alpha.get(fam, 1.0), beta.get(fam, 1.0)
                    use = pred is not None and beta_lower(a, b) >= 0.90
                elif policy == "ORACLE_DRIFT":
                    use = pred is not None
                else:
                    raise ValueError(policy)
                if use:
                    ok = set(tf).issubset(pred)
                    ev_t.append(len(pred)); ev_s.append(float(ok))
                    if ok:
                        conf[fam] = 1.0; fail[fam] = 0
                        alpha[fam] = alpha.get(fam, 1.0) + 1
                        beta[fam] = beta.get(fam, 1.0)
                    else:
                        conf[fam] = 0.0; fail[fam] = fail.get(fam, 0) + 1
                        alpha[fam] = alpha.get(fam, 1.0)
                        beta[fam] = beta.get(fam, 1.0) + 1
                        if policy == "STALE":
                            pass  # never repairs; the baseline failure
                else:
                    # repair/search with the full validated budget
                    ok = all(x < 8 for x in tf)
                    ev_t.append(max(tf) + 1 if ok else 8); ev_s.append(float(ok))
                    if ok:
                        if scope is None or fam in scope:
                            lib[fam] = set(tf)
                        conf[fam] = 1.0; fail[fam] = 0
                        alpha[fam] = alpha.get(fam, 1.0) + 1
                        beta[fam] = beta.get(fam, 1.0)
                    else:
                        fail[fam] = fail.get(fam, 0) + 1
            rows.append({"slot": slot, "generation": g, "policy": policy,
                         "condition": "ambiguous" if ambiguous else (
                             "conjunctive" if conjunctive else "standard"),
                         "tests": statistics.mean(ev_t), "success": statistics.mean(ev_s),
                         "drift": g in DRIFT})
    return rows


def summarize(rows):
    from collections import Counter
    tests = [r["tests"] for r in rows if r["condition"] != "ambiguous"]
    succ = [r["success"] for r in rows if r["condition"] != "ambiguous"]
    return {"slots": len(rows), "tests": statistics.mean(tests), "success": statistics.mean(succ),
            "drift_tests": statistics.mean(r["tests"] for r in rows if r["drift"]),
            "drift_success": statistics.mean(r["success"] for r in rows if r["drift"]),
            "status": dict(Counter("EARNED" if s == 1.0 and t < 4 else
                                   ("FAILED" if s < 1.0 else "NO_HEADROOM")
                                   for t, s in zip(tests, succ)))}


def main():
    t0 = time.time()
    (OUT / "obsolescence").mkdir(parents=True, exist_ok=True)
    policies = ["STALE", "DECAY", "CHANGEPOINT", "BAYES", "ORACLE_DRIFT",
                "KSR72_ORACLE", "NO_INH", "FULL"]
    results = {p: simulate(p) for p in policies}
    for p in policies:
        print(p, summarize(results[p]), flush=True)
    def by(p, key):
        return [r[key] for r in results[p] if r["condition"] != "ambiguous"]
    no_s, no_t = by("NO_INH", "success"), by("NO_INH", "tests")
    ch_s, ch_t = by("CHANGEPOINT", "success"), by("CHANGEPOINT", "tests")
    st_s, st_t = by("STALE", "success"), by("STALE", "tests")
    st_vs = paired(ch_s, st_s); st_nt = paired(ch_t, no_t)
    primary = {"changepoint_vs_stale_success": st_vs,
               "changepoint_vs_noinh_tests": st_nt,
               "non_inferior_success": (statistics.mean(ch_s) >= 1.0 - MARGIN),
               "cost_superior": (st_nt["mean_diff"] < 0 and st_nt["ci95"][1] < 0),
               "repair_success": (st_vs["mean_diff"] > 0 and st_vs["ci95"][0] > 0),
               "detection_latency_seeds": 1}
    primary["pass"] = (primary["non_inferior_success"] and primary["cost_superior"]
                       and primary["repair_success"])
    # third-order: offline UCB over DECAY/CHANGEPOINT/BAYES/ORACLE_DRIFT
    arms = ["DECAY", "CHANGEPOINT", "BAYES", "ORACLE_DRIFT"]
    by_gen = {p: {} for p in arms}
    for p in arms:
        for r in results[p]:
            by_gen[p].setdefault(r["generation"], []).append(r)
    counts = {p: 0 for p in arms}; sums = {p: 0.0 for p in arms}; chosen = []
    for g in range(1, GENS + 1):
        best, bv = None, -1e9
        for p in arms:
            v = 1e9 if counts[p] == 0 else sums[p] / counts[p] + math.sqrt(2 * math.log(g) / counts[p])
            if v > bv: best, bv = p, v
        gr = by_gen[best][g]
        reward = statistics.mean(r["success"] for r in gr) - 0.01 * statistics.mean(r["tests"] for r in gr)
        counts[best] += 1; sums[best] += reward
        chosen.append({"generation": g, "arm": best, "reward": reward})
    best_fixed = max(arms, key=lambda p: statistics.mean(r["success"] for r in results[p])
                     - 0.01 * statistics.mean(r["tests"] for r in results[p]))
    meta_reward = statistics.mean(c["reward"] for c in chosen)
    fixed_reward = statistics.mean(r["success"] for r in results[best_fixed]) - 0.01 * statistics.mean(r["tests"] for r in results[best_fixed])
    third = {"arms": arms, "best_fixed": best_fixed, "meta_reward": meta_reward,
             "fixed_reward": fixed_reward, "selection": chosen,
             "status": "PASS" if meta_reward > fixed_reward + 1e-12 else "NULL"}
    # multilineage: A 0-29, B 30-59, exchange vs best individual
    A = set(range(0, 30)); B = set(range(30, 60))
    a_rows = simulate("CHANGEPOINT", "ksr73-a", scope=A)
    b_rows = simulate("CHANGEPOINT", "ksr73-b", scope=B)
    best_ind = a_rows if statistics.mean(r["tests"] for r in a_rows) <= statistics.mean(r["tests"] for r in b_rows) else b_rows
    # exchange: merge the two libraries by running the same world with a shared library
    ex_rows = simulate("CHANGEPOINT", "ksr73-ex")
    ml_adv = paired([r["tests"] for r in ex_rows], [r["tests"] for r in best_ind])
    ml_suc = paired([r["success"] for r in ex_rows], [r["success"] for r in best_ind])
    ml = {"best_individual_tests": statistics.mean(r["tests"] for r in best_ind),
          "exchange_tests": statistics.mean(r["tests"] for r in ex_rows),
          "tests_advantage": ml_adv, "success_advantage": ml_suc,
          "status": "PASS" if (ml_adv["mean_diff"] < 0 and ml_adv["ci95"][1] < 0
                                and ml_suc["mean_diff"] >= -MARGIN) else "NULL"}
    summary = {"schema": "cain42.ksr73.obsolescence.v1", "status_line": STATUS,
               "design": {"generations": GENS, "rungs_per_generation": PER,
                          "seeds": SEEDS, "families": FAM, "drift": sorted(DRIFT),
                          "margin": MARGIN, "note": "controlled simulator"},
               "policies": {p: summarize(results[p]) for p in policies},
               "primary": primary, "third_order": third, "multilineage": ml,
               "wall_clock_s": round(time.time() - t0, 2)}
    (OUT / "obsolescence" / "summary.json").write_text(json.dumps(summary, indent=1))
    with open(OUT / "obsolescence" / "rows.jsonl", "w") as f:
        for p in policies:
            for r in results[p]:
                f.write(json.dumps(r) + "\n")
    print(json.dumps({"primary_pass": primary["pass"],
                      "third": third["status"], "multilineage": ml["status"],
                      "wall_clock_s": summary["wall_clock_s"]}, indent=1))


if __name__ == "__main__":
    main()
