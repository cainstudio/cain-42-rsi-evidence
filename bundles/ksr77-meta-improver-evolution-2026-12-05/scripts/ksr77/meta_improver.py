#!/usr/bin/env python3
"""KSR-77: evolving the intelligence that chooses what to invent.

KSR-76's world was a single totally-ordered ladder, so "which primitive" was
never a choice and a fixed threshold tied any meta-selector. KSR-77 uses
heterogeneous dependency DAGs plus a nonstationary regime shift:

  generations 1..10   regime A  (deep chains, fan-out hubs)
  generations 11..20  regime B  (flat, shuffled cost/demand trade-offs)

Primitive knowledge does NOT transfer across generations (primitives are
curriculum-specific). Only the meta-policy (continuous decision weights) and
failure lessons transfer. This isolates second-order intelligence: does
learning how to invent, including detecting that the environment changed,
transfer to unseen invention problems?

Policy score for candidate primitive p:
    w0*demand + w1*(1/cost_est) + w2*novelty + w3*prereq_hint + w4

Meta-improver: (1+C) evolution strategy on w with paired common random
numbers, sigma decay, and a regime-shift detector that re-opens exploration
when recent reward drops. Confirmatory evaluation uses held-out families and
seeds never seen in meta-training.

Controlled simulator; no AGI/RSI/Level-E claim and no empirical-learning claim.
"""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cain.decidability.stats import paired  # noqa: E402

OUT = ROOT / "artifacts" / "ksr77"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
K = 6
BUDGET = 10
MAX_STEPS = 12
TPG = 12
EVAL_TASKS = 24
GENS = 20
TRAIN_A = ("deep", "fanout")       # generations 1..G/2
TRAIN_B = ("flat", "shuffled")     # generations G/2+1..G
HELDOUT_FAMILIES = ("reversed", "mixed")
INIT = [1.0, 0.5, 0.2, 1.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]


def R(*parts):
    return random.Random("|".join(str(p) for p in parts))


# --------------------------------------------------------------------------
# Curricula
# --------------------------------------------------------------------------
def generate_curriculum(seed, family):
    rng = R(seed, family, "curriculum")
    perm = list(range(K))
    rng.shuffle(perm)
    rank = {p: i for i, p in enumerate(perm)}
    prereq = {p: set() for p in range(K)}

    if family == "deep":
        for i in range(1, K):
            prereq[perm[i]] = {perm[i - 1]}
        pop = {perm[i]: (1.0 if i == K - 1 else 0.35) for i in range(K)}
    elif family == "reversed":
        for i in range(1, K):
            prereq[perm[i]] = {perm[i - 1]}
        pop = {perm[i]: (1.0 if i == 0 else 0.35) for i in range(K)}
    elif family == "fanout":
        hub = perm[0]
        for p in range(K):
            if p != hub and rng.random() < 0.7:
                prereq[p] = {hub}
        pop = {p: (1.0 if p != hub else 0.2) for p in range(K)}
    elif family == "flat":
        for i in range(1, K):
            if rng.random() < 0.2:
                prereq[perm[i]] = {perm[rng.randrange(i)]}
        pop = {p: rng.choice([0.2, 0.5, 0.8, 1.0]) for p in range(K)}
    elif family == "shuffled":
        for i in range(1, K):
            if rng.random() < 0.4:
                prereq[perm[i]] = {perm[rng.randrange(i)]}
        pop = {p: rng.choice([0.15, 0.4, 0.7, 1.0]) for p in range(K)}
    elif family == "mixed":
        hub = perm[0]
        for i in range(1, K):
            if rng.random() < 0.5:
                prereq[perm[i]] = {perm[i - 1]}
            if perm[i] != hub and rng.random() < 0.3:
                prereq[perm[i]].add(hub)
        pop = {p: rng.choice([0.2, 0.5, 0.8, 1.0]) for p in range(K)}
    else:
        raise ValueError(family)

    cost = {p: rng.choice([1, 1, 2, 2, 3]) for p in range(K)}
    if family == "fanout":
        cost[perm[0]] = 3
    if family in ("deep", "reversed"):
        cost[perm[0]] = 1
        cost[perm[K - 1]] = 2

    templates = []
    for _ in range(48):
        n = 1 if rng.random() < 0.60 else (2 if rng.random() < 0.85 else 3)
        chosen = set()
        while len(chosen) < n:
            chosen.add(rng.choices(range(K),
                                   weights=[pop[p] for p in range(K)])[0])
        templates.append(frozenset(chosen))

    depth = {}
    for p in range(K):
        d, frontier, seen = 0, set(prereq[p]), set()
        while frontier:
            q = frontier.pop()
            if q in seen:
                continue
            seen.add(q)
            d += 1
            frontier |= prereq[q]
        depth[p] = d

    return {"seed": seed, "family": family, "prereq": prereq, "cost": cost,
            "templates": templates, "rank": rank, "depth": depth,
            "popularity": pop}


def sample_tasks(cur, rng, n):
    return [rng.choice(cur["templates"]) for _ in range(n)]


# --------------------------------------------------------------------------
# Policies
# --------------------------------------------------------------------------
def _features(p, dem, cost_est, attempts, prereq_hint, w, ablate_failmem, ctx):
    dmax = max(dem.values()) if dem else 1.0
    d = 0.0 if ablate_failmem else dem.get(p, 0.0) / max(1.0, dmax)
    inv = 1.0 / max(0.5, cost_est.get(p, 2.0))
    nov = 1.0 if attempts.get(p, 0) == 0 else 0.0
    ph = 1.0 if (not ablate_failmem and p in prereq_hint) else 0.0
    att = ctx.get("attempts_total", 0)
    br = (ctx.get("blocked", 0) / att) if att else 0.0
    obs = ctx.get("cost_obs") or [2.0]
    cp = (sum(obs) / len(obs)) / 3.0
    return (w[0] * d + w[1] * inv + w[2] * nov + w[3] * ph + w[4]
            + w[5] * d * br + w[6] * ph * br + w[7] * nov * (1.0 - br)
            + w[8] * d * cp + w[9] * inv * cp)


def make_chain(w, ablate_failmem=False):
    def policy(cur, cands, dem, cost_est, attempts, failed, prereq_hint,
               too_expensive, first_seen, rng, ctx):
        cands = [p for p in cands if p not in too_expensive]
        if not cands:
            return None
        return max(cands, key=lambda p: (
            _features(p, dem, cost_est, attempts, prereq_hint, w,
                      ablate_failmem, ctx),
            dem.get(p, 0.0) if not ablate_failmem else 0.0,
            -cost_est.get(p, 2.0), -p))
    return policy


def policy_fixed_index(cur, cands, dem, cost_est, attempts, failed,
                       prereq_hint, too_expensive, first_seen, rng, ctx):
    cands = [p for p in cands if p not in too_expensive]
    return min(cands) if cands else None


def _pref(p, prereq_hint):
    return 1 if p in prereq_hint else 0


def policy_cheapest(cur, cands, dem, cost_est, attempts, failed,
                    prereq_hint, too_expensive, first_seen, rng, ctx):
    """True-cost oracle baseline (costs are the curriculum's real prices)."""
    cands = [p for p in cands if p not in too_expensive]
    if not cands:
        return None
    return min(cands, key=lambda p: (-_pref(p, prereq_hint), cur["cost"][p],
                                     -dem.get(p, 0.0), p))


def policy_most_demand(cur, cands, dem, cost_est, attempts, failed,
                       prereq_hint, too_expensive, first_seen, rng, ctx):
    """True-demand oracle baseline (uses the curriculum's real task weights)."""
    cands = [p for p in cands if p not in too_expensive]
    if not cands:
        return None
    return max(cands, key=lambda p: (_pref(p, prereq_hint), cur["popularity"][p],
                                     -cur["cost"][p], -p))


def policy_frozen76(cur, cands, dem, cost_est, attempts, failed,
                    prereq_hint, too_expensive, first_seen, rng, ctx):
    """KSR-76 rule: follow a revealed prerequisite; else act on repeated
    failure (threshold 2); else act on the first observed gap."""
    cands = [p for p in cands if p not in too_expensive]
    if not cands:
        return None
    ph = [p for p in cands if p in prereq_hint]
    if ph:
        return min(ph, key=lambda p: (first_seen.get(p, 999), p))
    hot = [p for p in cands if dem.get(p, 0.0) >= 2]
    if hot:
        return max(hot, key=lambda p: (dem.get(p, 0.0),
                                       -cost_est.get(p, 2.0), -p))
    return min(cands, key=lambda p: (first_seen.get(p, 999), p))


def policy_greedy_dc(cur, cands, dem, cost_est, attempts, failed,
                     prereq_hint, too_expensive, first_seen, rng, ctx):
    """Strong hand-coded fixed rule: demand/cost greedy + prerequisite
    following. No learning. This is the honest fixed baseline the meta-
    improver must beat to claim second-order value."""
    cands = [p for p in cands if p not in too_expensive]
    if not cands:
        return None
    ph = [p for p in cands if p in prereq_hint]
    pool = ph if ph else cands
    return max(pool, key=lambda p: (dem.get(p, 0.0) / max(0.5, cost_est.get(p, 2.0)),
                                    dem.get(p, 0.0), -cost_est.get(p, 2.0), -p))


def policy_random(cur, cands, dem, cost_est, attempts, failed,
                  prereq_hint, too_expensive, first_seen, rng, ctx):
    cands = [p for p in cands if p not in too_expensive]
    return rng.choice(cands) if cands else None


def policy_shuffled(cur, cands, dem, cost_est, attempts, failed,
                    prereq_hint, too_expensive, first_seen, rng, ctx):
    """Fixed random permutation per episode, independent of the hidden DAG."""
    cands = [p for p in cands if p not in too_expensive]
    if not cands:
        return None
    return min(cands, key=lambda p: (ctx["shuf_rank"][p], p))


POLICIES = {
    "FIXED_INDEX": policy_fixed_index,
    "CHEAPEST": policy_cheapest,
    "MOST_DEMAND": policy_most_demand,
    "FROZEN76": policy_frozen76,
    "GREEDY_DC": policy_greedy_dc,
    "RANDOM_ORDER": policy_random,
    "SHUFFLED_ORDER": policy_shuffled,
}


# --------------------------------------------------------------------------
# Episode
# --------------------------------------------------------------------------
def run_episode(policy, cur, seed, budget=BUDGET, max_steps=MAX_STEPS,
                eval_tasks=EVAL_TASKS):
    known = set()
    spent = 0
    demand = defaultdict(float)
    cost_est = {p: 2.0 for p in range(K)}
    attempts = defaultdict(int)
    failed = defaultdict(int)
    prereq_hint = set()
    too_expensive = set()
    first_seen = {}
    trace = []

    shuf = list(range(K))
    R(seed, "shuf").shuffle(shuf)
    ctx = {"shuf_rank": {p: i for i, p in enumerate(shuf)},
           "attempts_total": 0, "blocked": 0, "cost_obs": []}

    for step in range(max_steps):
        tasks = sample_tasks(cur, R(seed, "task", step), TPG)
        failing = [t for t in tasks if not t <= known]
        if not failing:
            break
        for t in failing:
            for p in t - known:
                if p not in first_seen:
                    first_seen[p] = len(first_seen)
                demand[p] += 1.0

        cands = [p for p in range(K) if p not in known]
        if not cands:
            break
        p = policy(cur, cands, demand, cost_est, attempts, failed,
                   prereq_hint, too_expensive, first_seen,
                   R(seed, "pick", step), ctx)
        if p is None:
            break
        attempts[p] += 1
        ctx["attempts_total"] += 1
        missing = [q for q in cur["prereq"][p] if q not in known]
        if missing:
            q = min(missing)
            prereq_hint.add(q)
            spent += 1
            failed[p] += 1
            ctx["blocked"] += 1
            trace.append({"step": step, "attempt": p, "result": "blocked",
                          "revealed": q, "spent": spent})
        else:
            c = cur["cost"][p]
            cost_est[p] = c
            ctx["cost_obs"].append(c)
            if spent + c <= budget:
                known.add(p)
                spent += c
                trace.append({"step": step, "attempt": p, "result": "invented",
                              "cost": c, "spent": spent})
            else:
                too_expensive.add(p)
                failed[p] += 1
                trace.append({"step": step, "attempt": p,
                              "result": "unaffordable", "cost": c,
                              "spent": spent})
        if spent >= budget:
            break

    ev = sample_tasks(cur, R(seed, "eval"), eval_tasks)
    success = sum(1 for t in ev if t <= known) / len(ev)
    return {"success": success, "spent": spent, "known": sorted(known),
            "reward": success - 0.08 * spent / budget, "trace": trace}


# --------------------------------------------------------------------------
# Meta-improver (second-order)
# --------------------------------------------------------------------------
def draw_init(rng):
    return [rng.uniform(-0.5, 2.0) for _ in range(len(INIT))]


def train_chain(seed_base, generations=GENS, n_curricula=6, n_cand=4,
                inherit=True, learn=True, ablate_failmem=False,
                shift_detect=True):
    rng = R(seed_base, "meta")
    w = list(INIT) if inherit else draw_init(rng)
    sigma = 0.35
    history = []
    accepts = 0
    prev_reward = None
    for g in range(1, generations + 1):
        if not inherit and g > 1:
            w = draw_init(rng)
        fams = TRAIN_A if g <= generations // 2 else TRAIN_B
        curs = [generate_curriculum(f"{seed_base}-train-{g}-{m}",
                                    fams[rng.randrange(len(fams))])
                for m in range(n_curricula)]
        base = [run_episode(make_chain(w, ablate_failmem), cur,
                            f"{seed_base}-pair-{g}-{m}")["reward"]
                for m, cur in enumerate(curs)]
        mean_base = statistics.mean(base)
        shift = False
        if (shift_detect and prev_reward is not None and g > 1
                and mean_base < prev_reward - 0.03):
            sigma = min(0.9, sigma * 2.2)
            shift = True

        cands = []
        if learn:
            for _ in range(n_cand):
                delta = [rng.gauss(0.0, sigma) for _ in range(len(w))]
                w2 = [max(-4.0, min(6.0, w[i] + delta[i]))
                      for i in range(len(w))]
                rs = [run_episode(make_chain(w2, ablate_failmem), cur,
                                  f"{seed_base}-pair-{g}-{m}")["reward"]
                      for m, cur in enumerate(curs)]
                diff = statistics.mean([rs[m] - base[m]
                                        for m in range(n_curricula)])
                cands.append({"diff": diff, "weights": w2})
            best = max(cands, key=lambda z: z["diff"])
            accepted = best["diff"] > 1e-9
            if accepted:
                w = best["weights"]
                accepts += 1
        else:
            accepted = False
            best = {"diff": 0.0, "weights": list(w)}

        history.append({"generation": g, "regime": "A" if g <= generations // 2 else "B",
                        "weights": list(w), "accepted": accepted,
                        "best_diff": best["diff"], "sigma": sigma,
                        "base_reward": mean_base, "shift_detected": shift,
                        "candidates": cands})
        prev_reward = mean_base
        sigma = max(0.03, sigma * 0.92)
    return w, history, accepts


def train_random_search(seed_base, generations=GENS, n_curricula=6, n_cand=4):
    """Compute-matched non-recursive optimiser: same evaluations, no inheritance."""
    rng = R(seed_base, "compute")
    w = list(INIT)
    history = []
    for g in range(1, generations + 1):
        fams = TRAIN_A if g <= generations // 2 else TRAIN_B
        curs = [generate_curriculum(f"{seed_base}-train-{g}-{m}",
                                    fams[rng.randrange(len(fams))])
                for m in range(n_curricula)]
        pool = [list(w)] + [[rng.uniform(-4.0, 6.0) for _ in range(len(w))]
                            for _ in range(n_cand)]
        scored = []
        for w2 in pool:
            rs = [run_episode(make_chain(w2), cur,
                              f"{seed_base}-pair-{g}-{m}")["reward"]
                  for m, cur in enumerate(curs)]
            scored.append((statistics.mean(rs), w2))
        scored.sort(key=lambda z: z[0], reverse=True)
        w = scored[0][1]
        history.append({"generation": g, "best_train_reward": scored[0][0],
                        "weights": list(w)})
    return w, history


# --------------------------------------------------------------------------
# Evaluation
# --------------------------------------------------------------------------
def evaluate(arm_policies, curricula, seed_base):
    rows = {a: [] for a in arm_policies}
    for i, cur in enumerate(curricula):
        for a, pol in arm_policies.items():
            r = run_episode(pol, cur, f"{seed_base}-eval-{i}")
            solved = max(1.0, r["success"] * EVAL_TASKS)
            rows[a].append({"i": i, "family": cur["family"],
                            "success": r["success"], "spent": r["spent"],
                            "tests": r["spent"],
                            "cost_per_solved": r["spent"] / solved,
                            "reward": r["reward"]})
    return rows


def fmt(x):
    return round(float(x), 4)


def main():
    t0 = time.time()
    pilot = "--pilot" in sys.argv
    confirm = "--confirm" in sys.argv
    gens = 20
    n_held = 300 if confirm else (120 if pilot else 240)
    held_prefix = "ksr77-conf" if confirm else "ksr77-held"
    (OUT / "generations").mkdir(parents=True, exist_ok=True)

    w_chain, hist, accepts = train_chain("ksr77", generations=gens)
    w_nolearn, _, _ = train_chain("ksr77-nolearn", generations=gens, learn=False)
    w_noinherit, _, _ = train_chain("ksr77-noinherit", generations=gens,
                                    inherit=False)
    w_nofailmem, _, _ = train_chain("ksr77-nofailmem", generations=gens,
                                    ablate_failmem=True)
    w_noshift, _, _ = train_chain("ksr77-noshift", generations=gens,
                                  shift_detect=False)
    w_compute, _ = train_random_search("ksr77-compute", generations=gens)
    w_reset = draw_init(R("ksr77-reset"))

    arms = {
        "CHAIN": make_chain(w_chain),
        "FROZEN76": POLICIES["FROZEN76"],
        "GREEDY_DC": POLICIES["GREEDY_DC"],
        "FIXED_INDEX": POLICIES["FIXED_INDEX"],
        "CHEAPEST": POLICIES["CHEAPEST"],
        "MOST_DEMAND": POLICIES["MOST_DEMAND"],
        "SHUFFLED_ORDER": POLICIES["SHUFFLED_ORDER"],
        "RANDOM_ORDER": POLICIES["RANDOM_ORDER"],
        "META_NO_LEARN": make_chain(w_nolearn),
        "META_NO_INHERIT": make_chain(w_noinherit),
        "META_NO_FAILMEM": make_chain(w_nofailmem, ablate_failmem=True),
        "META_NO_SHIFT": make_chain(w_noshift),
        "COMPUTE_MATCHED": make_chain(w_compute),
        "RESET": make_chain(w_reset),
    }

    held = [generate_curriculum(f"{held_prefix}-{i}",
                                HELDOUT_FAMILIES[i % len(HELDOUT_FAMILIES)])
            for i in range(n_held)]
    rows = evaluate(arms, held, held_prefix)

    # Control validity: measure how often each pair of arms makes the SAME
    # set of inventions. Mislabeled/duplicate controls show up as overlap ~1.
    sig = {a: [] for a in arms}
    dist_cur = held[:40]
    for i, cur in enumerate(dist_cur):
        for a, pol in arms.items():
            r = run_episode(pol, cur, f"ksr77-dist-{i}")
            sig[a].append(tuple(r["known"]))
    distinctness = {}
    names = list(arms)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            same = sum(1 for x, y in zip(sig[a], sig[b]) if x == y) / len(sig[a])
            distinctness[f"{a}__{b}"] = same
    duplicate_pairs = [k for k, v in distinctness.items() if v >= 0.98]

    summary_arms = {}
    for a, recs in rows.items():
        succ = [r["success"] for r in recs]
        spent = [r["spent"] for r in recs]
        summary_arms[a] = {
            "success": statistics.mean(succ),
            "tests": statistics.mean(spent),
            "cost_per_solved": statistics.mean(r["cost_per_solved"] for r in recs),
            "reward": statistics.mean(r["reward"] for r in recs)}

    def pair(a, b, key="success"):
        return paired([r[key] for r in rows[a]], [r[key] for r in rows[b]])

    controls = ["FROZEN76", "GREEDY_DC", "FIXED_INDEX", "CHEAPEST", "MOST_DEMAND",
                "SHUFFLED_ORDER", "RANDOM_ORDER", "META_NO_LEARN",
                "META_NO_INHERIT", "META_NO_FAILMEM", "META_NO_SHIFT",
                "COMPUTE_MATCHED", "RESET"]
    comparisons = {f"CHAIN_vs_{c}": {"success": pair("CHAIN", c, "success"),
                                     "cost_per_solved": pair("CHAIN", c, "cost_per_solved"),
                                     "tests": pair("CHAIN", c, "tests")}
                   for c in controls}

    # second-order learning curve on validation curricula (both regimes)
    val = [generate_curriculum(f"ksr77-val-{i}",
                               (TRAIN_A + TRAIN_B)[i % 4])
           for i in range(96)]
    curve = []
    per_val = {i: [] for i in range(len(val))}
    for h in hist:
        pol = make_chain(h["weights"])
        rs = [run_episode(pol, cur, f"ksr77-val-eval-{i}")
              for i, cur in enumerate(val)]
        for i, r in enumerate(rs):
            per_val[i].append(r["success"])
        curve.append({"generation": h["generation"], "regime": h["regime"],
                      "success": statistics.mean(r["success"] for r in rs),
                      "spent": statistics.mean(r["spent"] for r in rs),
                      "weights": h["weights"], "accepted": h["accepted"],
                      "shift_detected": h["shift_detected"]})
    xs = [c["generation"] for c in curve]
    mx = statistics.mean(xs)
    den = sum((x - mx) ** 2 for x in xs)
    ys = [c["success"] for c in curve]
    my = statistics.mean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else 0.0
    val_slopes = []
    for i, vals in per_val.items():
        myy = statistics.mean(vals)
        val_slopes.append(sum((x - mx) * (y - myy)
                              for x, y in zip(xs, vals)) / den)
    slope_ci = paired(val_slopes, [0.0] * len(val_slopes))["ci95"]
    # post-shift adaptivity: gen 11-13 vs gen 18-20
    early = [c["success"] for c in curve if 11 <= c["generation"] <= 13]
    late = [c["success"] for c in curve if 18 <= c["generation"] <= 20]
    post_shift = {"early": statistics.mean(early), "late": statistics.mean(late),
                  "delta": statistics.mean(late) - statistics.mean(early)}

    # Preregistered fixed-order family; the MOST_DEMAND/CHEAPEST oracles and
    # the hand-coded GREEDY_DC are reported separately, not used for H4.
    fixed_order_family = ["FROZEN76", "FIXED_INDEX", "CHEAPEST",
                          "SHUFFLED_ORDER", "RANDOM_ORDER"]
    best_fixed = max(fixed_order_family,
                     key=lambda a: (summary_arms[a]["success"],
                                    -summary_arms[a]["cost_per_solved"]))

    prim = {
        "H1_capability_vs_frozen": comparisons["CHAIN_vs_FROZEN76"]["success"],
        "H1_capability_vs_fixed_index": comparisons["CHAIN_vs_FIXED_INDEX"]["success"],
        "H2_efficiency_vs_frozen": comparisons["CHAIN_vs_FROZEN76"]["cost_per_solved"],
        "H3_meta_vs_no_learn": comparisons["CHAIN_vs_META_NO_LEARN"]["success"],
        "H3_meta_vs_no_inherit": comparisons["CHAIN_vs_META_NO_INHERIT"]["success"],
        "H4_transfer_vs_best_fixed": pair("CHAIN", best_fixed, "success"),
        "H5_learning_curve_slope": slope,
        "H5_learning_curve_ci": slope_ci,
        "H6_post_shift": post_shift,
        "best_fixed_control": best_fixed,
    }
    prim["H1_pass"] = (prim["H1_capability_vs_frozen"]["ci95"][0] > 0
                       and prim["H1_capability_vs_fixed_index"]["ci95"][0] > 0)
    prim["H2_pass"] = (prim["H2_efficiency_vs_frozen"]["mean_diff"] < 0
                       and prim["H2_efficiency_vs_frozen"]["ci95"][1] < 0)
    prim["H3_pass"] = (prim["H3_meta_vs_no_learn"]["ci95"][0] > 0
                       and prim["H3_meta_vs_no_inherit"]["ci95"][0] > 0)
    prim["H4_pass"] = prim["H4_transfer_vs_best_fixed"]["ci95"][0] > 0
    prim["H5_pass"] = slope > 0 and slope_ci[0] > 0
    prim["H6_pass"] = post_shift["delta"] > 0
    prim["pass"] = all(prim[k] for k in ("H1_pass", "H2_pass", "H3_pass",
                                        "H4_pass", "H5_pass", "H6_pass"))

    # third-order: offline UCB selection between frozen and chain per generation
    by_gen = {"FROZEN76": defaultdict(list), "CHAIN": defaultdict(list)}
    for g in range(1, gens + 1):
        fams = TRAIN_A if g <= gens // 2 else TRAIN_B
        gvals = [generate_curriculum(f"ksr77-third-{g}-{i}",
                                     fams[i % len(fams)])
                 for i in range(24)]
        for a in ("FROZEN76", "CHAIN"):
            for i, cur in enumerate(gvals):
                by_gen[a][g].append(run_episode(arms[a], cur,
                                                f"ksr77-third-{g}-{i}")["reward"])
    counts = {a: 0 for a in by_gen}
    sums = {a: 0.0 for a in by_gen}
    sel = []
    for g in range(1, gens + 1):
        best, bv = None, -1e9
        for a in by_gen:
            v = (1e9 if counts[a] == 0 else
                 sums[a] / counts[a] + math.sqrt(2 * math.log(g) / counts[a]))
            if v > bv:
                best, bv = a, v
        rew = statistics.mean(by_gen[best][g])
        counts[best] += 1
        sums[best] += rew
        sel.append({"generation": g, "arm": best, "reward": rew})
    meta_rew = statistics.mean(s["reward"] for s in sel)
    fixed_rew = max(statistics.mean([r for g in by_gen[a] for r in by_gen[a][g]])
                    for a in by_gen)
    third = {"selection": sel, "meta_reward": meta_rew,
             "fixed_reward": fixed_rew,
             "status": "PASS" if meta_rew > fixed_rew + 1e-9 else "NULL"}

    per_family = {}
    for a, recs in rows.items():
        byf = defaultdict(list)
        for r in recs:
            byf[r["family"]].append(r["success"])
        per_family[a] = {f: statistics.mean(v) for f, v in byf.items()}
    ch = [r["success"] for r in rows["CHAIN"]]
    fr = [r["success"] for r in rows["FROZEN76"]]
    ni = [r["success"] for r in rows["META_NO_INHERIT"]]
    negative_transfer = {
        "vs_frozen76": sum(1 for a, b in zip(ch, fr) if a < b - 1e-12) / len(ch),
        "vs_no_inherit": sum(1 for a, b in zip(ch, ni) if a < b - 1e-12) / len(ch),
    }

    summary = {
        "schema": "cain42.ksr77.meta_improver.v1",
        "status_line": STATUS,
        "design": {"generations": gens, "primitives": K, "budget": BUDGET,
                   "regime_A": list(TRAIN_A), "regime_B": list(TRAIN_B),
                   "heldout_families": list(HELDOUT_FAMILIES),
                   "heldout_curricula": n_held,
                   "note": "primitives do not transfer across generations; only the meta-policy does"},
        "arms": summary_arms,
        "primary": prim,
        "fixed_order_best": best_fixed,
        "oracle_comparison": pair("CHAIN", "MOST_DEMAND", "success"),
        "per_family": per_family,
        "negative_transfer": negative_transfer,
        "sesoi_success": 0.03,
        "comparisons": comparisons,
        "learning_curve": curve,
        "meta_history": hist,
        "meta_accepts": accepts,
        "third_order": third,
        "control_distinctness": {"overlap": distinctness,
                                 "duplicate_pairs": duplicate_pairs,
                                 "n_curricula": len(dist_cur)},
        "weights": {"chain": w_chain, "no_learn": w_nolearn,
                    "no_inherit": w_noinherit, "no_failmem": w_nofailmem,
                    "no_shift": w_noshift, "compute_matched": w_compute,
                    "reset": w_reset},
        "wall_clock_s": round(time.time() - t0, 2),
        "pilot": pilot, "confirmatory": confirm, "held_prefix": held_prefix,
    }
    suffix = "_confirm" if confirm else ("_pilot" if pilot else "")
    (OUT / "generations" / f"summary{suffix}.json").write_text(
        json.dumps(summary, indent=1))
    with open(OUT / "generations" / f"rows{suffix}.jsonl", "w") as f:
        for a, recs in rows.items():
            for r in recs:
                f.write(json.dumps({"arm": a, **r}) + "\n")

    print("ARMS (held-out families %s)" % (HELDOUT_FAMILIES,))
    for a in sorted(summary_arms, key=lambda z: -summary_arms[z]["success"]):
        v = summary_arms[a]
        print(f"  {a:16s} success={v['success']:.4f} spent={v['tests']:.3f} "
              f"cost/solved={v['cost_per_solved']:.3f}")
    print("PRIMARY:")
    for k in ("H1_pass", "H2_pass", "H3_pass", "H4_pass", "H5_pass",
              "H6_pass", "pass"):
        print(f"  {k}={prim[k]}")
    print("  H1 frozen:", fmt(prim["H1_capability_vs_frozen"]["mean_diff"]),
          prim["H1_capability_vs_frozen"]["ci95"])
    print("  H1 index:", fmt(prim["H1_capability_vs_fixed_index"]["mean_diff"]),
          prim["H1_capability_vs_fixed_index"]["ci95"])
    print("  H2 cost/solved:", fmt(prim["H2_efficiency_vs_frozen"]["mean_diff"]),
          prim["H2_efficiency_vs_frozen"]["ci95"])
    print("  H3 no-learn:", fmt(prim["H3_meta_vs_no_learn"]["mean_diff"]),
          prim["H3_meta_vs_no_learn"]["ci95"])
    print("  H3 no-inherit:", fmt(prim["H3_meta_vs_no_inherit"]["mean_diff"]),
          prim["H3_meta_vs_no_inherit"]["ci95"])
    print("  H4 best fixed (%s):" % best_fixed,
          fmt(prim["H4_transfer_vs_best_fixed"]["mean_diff"]),
          prim["H4_transfer_vs_best_fixed"]["ci95"])
    print("  H5 slope:", fmt(slope), slope_ci)
    print("  H6 post-shift:", post_shift)
    print("  chain weights:", [round(x, 3) for x in w_chain])
    print("  third:", third["status"], "meta/fixed", round(meta_rew, 4),
          round(fixed_rew, 4))
    print("  shift detections:", sum(1 for h in hist if h["shift_detected"]),
          "accepts:", accepts)
    print("  duplicate controls:", duplicate_pairs if duplicate_pairs else "none")


if __name__ == "__main__":
    main()
