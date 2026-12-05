#!/usr/bin/env python3
"""KSR-72 primary experiment: efficiency-reliability trade-off on the KSR-71 world.

Same 25 generations x 12 rungs x 20 seeds x 60 families, same shifts at
generations 8/16/24 and conjunctive generations every 5th. Fresh KSR-72 seeds.

Policies:
  KSR71        inherited detectors, failure-driven budget (KSR-71 baseline)
  CONFIDENCE   inherited detectors + confidence gating/revalidation
  CONTEXT      reset/retire the detector library at each shift
  NO_INH       search every rung (reliability control)
  FULL         one detector for everything (unfiltered control)
  COMPUTE      fixed 2-test flat search (compute-matched control)
  META         offline UCB selection over KSR71/CONFIDENCE/CONTEXT arms
  META2        third-order selection between greedy and UCB meta-rules

Primary: CONFIDENCE success is non-inferior to NO_INH with margin 0.01
AND CONFIDENCE tests are lower than NO_INH with CI upper < 0.
"""
from __future__ import annotations
import json, math, os, statistics, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cain"))
from cain.ksr71_clean.run import active_window, target_features  # noqa: E402
from cain.decidability.stats import paired  # noqa: E402

OUT = ROOT / "artifacts" / "ksr72"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
GENS, PER_GEN, SEEDS, FAMILIES = 25, 12, 20, 60
SHIFTS = {8, 16, 24}
BUDGET0 = 5
MARGIN = 0.01
SESOI_TESTS = 1.0
SEED_ROOT = os.environ.get("KSR72_SEED", "ksr72-confirm")


def R(*p):
    import random
    return random.Random("|".join(str(x) for x in p))


def fresh():
    return {"library": {}, "budget": {}, "full": None, "conf": {}}


def run_policy(policy, seed_root=SEED_ROOT):
    state = fresh()
    slot_rows = []
    slot_id = 200
    for g in range(1, GENS + 1):
        active = active_window(g)
        conjunctive = (g % 5 == 0)
        if policy == "CONTEXT" and g in SHIFTS:
            state = fresh()
        pending = {}
        gen = []
        for r in range(1, PER_GEN + 1):
            slot_id += 1
            ambiguous = (slot_id % 75 == 0)
            ev_tests, ev_ok = [], 0
            first_tests, noinh_tests, full_tests = [], [], []
            for i in range(SEEDS):
                fam = R(seed_root, "train", slot_id, i).choice(active)
                tf = target_features(fam, conjunctive)
                first_tests.append(max(tf) + 1)
                noinh_tests.append(max(tf) + 1)
                if state["full"] is None:
                    state["full"] = tf[0]
                same = all(x == state["full"] for x in tf)
                full_tests.append(len(tf) if same else 2)
                if ambiguous:
                    ev_tests.append(0); ev_ok += 1
                    continue
                if policy == "FULL":
                    ev_tests.append(len(tf) if same else 2)
                    ev_ok += int(same)
                    continue
                if policy == "COMPUTE":
                    ok = all(x < 2 for x in tf)
                    ev_tests.append(2); ev_ok += int(ok)
                    continue
                if policy == "NO_INH":
                    ev_tests.append(max(tf) + 1); ev_ok += 1
                    continue
                lib = state["library"]
                known = fam in lib and set(tf).issubset(set(lib[fam]))
                conf = state["conf"].get(fam, 1.0)
                if policy == "CONFIDENCE":
                    if known and (conjunctive or conf < 0.8):
                        budget = 8
                        ok = all(x < budget for x in tf)
                        ev_tests.append(len(tf) + 1); ev_ok += int(ok)
                        if ok:
                            lib.setdefault(fam, [])
                            lib[fam] = sorted(set(lib[fam]) | set(tf))
                            state["conf"][fam] = 1.0
                        else:
                            state["budget"][fam] = min(8, budget + 1)
                            state["conf"][fam] = max(0.0, conf - 0.25)
                    elif known:
                        ev_tests.append(len(tf)); ev_ok += 1
                        state["conf"][fam] = min(1.0, conf + 0.1)
                    else:
                        # Reliability rule: unseen families receive the full validated
                        # feature budget (8), not the KSR-71 default (5). This is the
                        # confidence intervention; it pays tests now to avoid a failed rung.
                        budget = 8
                        ok = all(x < budget for x in tf)
                        ev_tests.append(max(tf) + 1 if ok else budget)
                        ev_ok += int(ok)
                        if ok:
                            pending[fam] = sorted(set(pending.get(fam, [])) | set(tf))
                            state["conf"][fam] = 1.0
                        else:
                            state["budget"][fam] = min(8, budget + 1)
                            state["conf"][fam] = max(0.0, conf - 0.25)
                else:  # KSR71
                    if known:
                        ev_tests.append(len(tf)); ev_ok += 1
                    else:
                        budget = state["budget"].get(fam, BUDGET0)
                        ok = all(x < budget for x in tf)
                        ev_tests.append(max(tf) + 1 if ok else budget)
                        ev_ok += int(ok)
                        if ok:
                            pending[fam] = sorted(set(pending.get(fam, [])) | set(tf))
                        else:
                            state["budget"][fam] = min(8, budget + 1)
            ev_mean = statistics.mean(ev_tests)
            first_mean = statistics.mean(first_tests)
            if ambiguous:
                status = "DECLINED_CORRECT"
            elif ev_ok < SEEDS:
                status = "FAILED"
            elif ev_mean >= first_mean - 1e-9:
                status = "INVALID_NO_HEADROOM"
            else:
                status = "EARNED"
            rec = {"slot": slot_id, "generation": g, "condition":
                   "conjunctive" if conjunctive else ("ambiguous" if ambiguous else "standard"),
                   "policy": policy, "tests": ev_mean,
                   "success": ev_ok / SEEDS, "first_tests": first_mean,
                   "no_inh_tests": statistics.mean(noinh_tests),
                   "full_tests": statistics.mean(full_tests),
                   "status": status,
                   "headroom": first_mean - ev_mean}
            slot_rows.append(rec); gen.append(rec)
        for fam, tf in pending.items():
            state["library"].setdefault(fam, [])
            state["library"][fam] = sorted(set(state["library"][fam]) | set(tf))
        # generation summary attached later
    return slot_rows


def summarize(rows):
    tests = [r["tests"] for r in rows if r["status"] != "DECLINED_CORRECT"]
    succ = [r["success"] for r in rows if r["status"] != "DECLINED_CORRECT"]
    from collections import Counter
    return {"slots": len(rows), "mean_tests": statistics.mean(tests),
            "success": statistics.mean(succ),
            "status_counts": dict(Counter(r["status"] for r in rows)),
            "earned": sum(1 for r in rows if r["status"] == "EARNED"),
            "invalid": sum(1 for r in rows if r["status"] == "INVALID_NO_HEADROOM"),
            "failed": sum(1 for r in rows if r["status"] == "FAILED"),
            "declined": sum(1 for r in rows if r["status"] == "DECLINED_CORRECT")}


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "tradeoff").mkdir(exist_ok=True)
    policies = ["KSR71", "CONFIDENCE", "CONTEXT", "NO_INH", "FULL", "COMPUTE"]
    results = {}
    for p in policies:
        rows = run_policy(p)
        results[p] = rows
        print(p, summarize(rows), flush=True)

    # primary non-inferiority and cost tests, paired by slot
    def vec(p, key):
        # paired on the non-declined slots of CONFIDENCE/NO_INH
        return [r[key] for r in results[p] if r["status"] != "DECLINED_CORRECT"]
    conf_s = vec("CONFIDENCE", "success"); no_s = vec("NO_INH", "success")
    conf_t = vec("CONFIDENCE", "tests"); no_t = vec("NO_INH", "tests")
    st_s = paired(conf_s, no_s)
    st_t = paired(conf_t, no_t)
    noninf = {"margin": MARGIN, "mean_diff": st_s["mean_diff"], "ci95": st_s["ci95"],
              "mde80": st_s["mde80"],
              "non_inferior": (st_s["mean_diff"] >= -MARGIN and st_s["ci95"][0] > -MARGIN),
              "tests_mean_diff": st_t["mean_diff"], "tests_ci95": st_t["ci95"],
              "tests_mde80": st_t["mde80"],
              "cost_superior": (st_t["mean_diff"] < 0 and st_t["ci95"][1] < 0)}
    k71_s = [r["success"] for r in results["KSR71"] if r["status"] != "DECLINED_CORRECT"]
    k71_t = [r["tests"] for r in results["KSR71"] if r["status"] != "DECLINED_CORRECT"]
    st_k71_s = paired(k71_s, no_s); st_k71_t = paired(k71_t, no_t)
    k71_noninf = (st_k71_s["mean_diff"] >= -MARGIN and st_k71_s["ci95"][0] > -MARGIN)

    # META: offline UCB over KSR71/CONFIDENCE/CONTEXT, using past generations only
    arms = ["KSR71", "CONFIDENCE", "CONTEXT"]
    by_gen = {p: {} for p in arms}
    for p in arms:
        for r in results[p]:
            by_gen[p].setdefault(r["generation"], []).append(r)
    counts = {p: 0 for p in arms}; sums = {p: 0.0 for p in arms}
    chosen = []
    for g in range(1, GENS + 1):
        best, best_v = None, -1e9
        for p in arms:
            if counts[p] == 0:
                v = 1e9
            else:
                avg = sums[p] / counts[p]
                v = avg + math.sqrt(2 * math.log(g) / counts[p])
            if v > best_v:
                best, best_v = p, v
        gr = by_gen[best][g]
        reward = statistics.mean(r["success"] for r in gr) - 0.01 * statistics.mean(r["tests"] for r in gr)
        counts[best] += 1; sums[best] += reward
        chosen.append({"generation": g, "arm": best, "reward": reward,
                       "success": statistics.mean(r["success"] for r in gr),
                       "tests": statistics.mean(r["tests"] for r in gr)})
    meta_tests = statistics.mean(c["tests"] for c in chosen)
    meta_success = statistics.mean(c["success"] for c in chosen)

    # META2: third-order selection between greedy and UCB meta-rules.
    # Both rules use logged arms; the third-order layer picks the rule with lower
    # cumulative regret over a trailing window.
    def meta_rule(kind):
        counts2 = {p: 0 for p in arms}; sums2 = {p: 0.0 for p in arms}
        out = []
        for g in range(1, GENS + 1):
            best, best_v = None, -1e9
            for p in arms:
                if counts2[p] == 0:
                    v = 1e9 if kind == "UCB" else 0.0
                else:
                    avg = sums2[p] / counts2[p]
                    v = avg + (math.sqrt(2 * math.log(g) / counts2[p]) if kind == "UCB" else 0.0)
                if v > best_v:
                    best, best_v = p, v
            gr = by_gen[best][g]
            reward = statistics.mean(r["success"] for r in gr) - 0.01 * statistics.mean(r["tests"] for r in gr)
            counts2[best] += 1; sums2[best] += reward
            out.append({"generation": g, "arm": best, "reward": reward,
                        "success": statistics.mean(r["success"] for r in gr),
                        "tests": statistics.mean(r["tests"] for r in gr)})
        return out
    greedy = meta_rule("GREEDY"); ucb = meta_rule("UCB")
    cum_g, cum_u = 0.0, 0.0; m2 = []
    for g in range(GENS):
        # choose the rule with the higher trailing-5 reward before seeing g
        if g < 5:
            rule, best = "UCB", ucb[g]
        else:
            rg = statistics.mean(x["reward"] for x in greedy[max(0, g - 5):g])
            ru = statistics.mean(x["reward"] for x in ucb[max(0, g - 5):g])
            rule, best = ("GREEDY", greedy[g]) if rg > ru else ("UCB", ucb[g])
        m2.append({**best, "rule": rule})

    summary = {
        "schema": "cain42.ksr72.tradeoff.v1", "status_line": STATUS,
        "design": {"generations": GENS, "rungs_per_generation": PER_GEN,
                   "seeds": SEEDS, "families": FAMILIES, "splits": sorted(SHIFTS),
                   "fresh_seed_root": SEED_ROOT, "margin_success": MARGIN,
                   "sesoi_tests": SESOI_TESTS,
                   "note": "controlled simulator; same world as KSR-71, fresh seeds"},
        "policies": {p: summarize(results[p]) for p in policies},
        "primary": {"confidence_vs_no_inheritance": noninf,
                    "ksr71_vs_no_inheritance": {
                        "success_mean_diff": st_k71_s["mean_diff"],
                        "success_ci95": st_k71_s["ci95"],
                        "non_inferior_at_margin": k71_noninf,
                        "tests_mean_diff": st_k71_t["mean_diff"],
                        "tests_ci95": st_k71_t["ci95"]}},
        "meta": {"selection": chosen, "mean_tests": meta_tests,
                 "success": meta_success,
                 "arms": arms, "note": "offline UCB over logged arms, past generations only"},
        "meta2": {"selection": m2,
                  "mean_tests": statistics.mean(x["tests"] for x in m2),
                  "success": statistics.mean(x["success"] for x in m2),
                  "note": "third-order selection between greedy and UCB meta-rules; logged arms"},
        "wall_clock_s": round(time.time() - t0, 2),
    }
    (OUT / "tradeoff" / "tradeoff_summary.json").write_text(json.dumps(summary, indent=1))
    with open(OUT / "tradeoff" / "slot_rows.jsonl", "w") as f:
        for p in policies:
            for r in results[p]:
                f.write(json.dumps(r) + "\n")
    print(json.dumps({"primary": noninf, "k71_noninf": k71_noninf,
                      "meta_tests": meta_tests, "meta_success": meta_success,
                      "wall_clock_s": summary["wall_clock_s"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
