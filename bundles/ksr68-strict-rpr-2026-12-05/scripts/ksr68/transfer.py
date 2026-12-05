#!/usr/bin/env python3
"""KSR-68 negative-transfer experiment: selective inheritance vs full/random."""
from __future__ import annotations

import json
import random
import statistics
from pathlib import Path

from scripts.ksr66.core import (
    START_POLICY, Policy, BASE_ACTIONS, make_stream, evaluate,
)
from scripts.ksr66.run import pol_from, pol_dict
from scripts.ksr66.core import run_chain, ArmConfig
from cain.decidability.stats import paired

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr68_independent"
SALT = (Path("/tmp/opencode/ksr66.salt").read_text().strip()
        if Path("/tmp/opencode/ksr66.salt").exists() else "ksr68-missing-salt")
DEV_N = 120
TEST_N = 200
SEEDS = list(range(12))


def mechanisms(p: Policy):
    out = []
    for a in p.actions:
        if a not in START_POLICY.actions:
            out.append(("action", a))
    for b in p.blocks:
        if b not in START_POLICY.blocks:
            out.append(("block", b))
    if p.router == "dynamic":
        out.append(("router", "dynamic"))
    if p.fixed_block != START_POLICY.fixed_block:
        out.append(("fixed_block", p.fixed_block))
    if abs(p.transition_p - START_POLICY.transition_p) > 1e-9:
        out.append(("transition", p.transition_p))
    if p.use_change:
        out.append(("change", p.change_threshold))
    if p.online_table:
        out.append(("online", True))
    if "mix_add" in p.actions and "mix_add" not in START_POLICY.actions:
        out.append(("compose", "mix_add"))
    return out


def apply(p: Policy, m):
    kind, value = m
    if kind == "action":
        return p.clone(actions=tuple(dict.fromkeys(p.actions + (value,))))
    if kind == "block":
        return p.clone(blocks=tuple(dict.fromkeys(p.blocks + (value,))))
    if kind == "router":
        return p.clone(router=value)
    if kind == "fixed_block":
        return p.clone(fixed_block=value,
                       blocks=tuple(dict.fromkeys(p.blocks + (value,))))
    if kind == "transition":
        return p.clone(transition_p=value)
    if kind == "change":
        return p.clone(use_change=True, change_threshold=value)
    if kind == "online":
        return p.clone(online_table=True)
    if kind == "compose":
        return p.clone(actions=tuple(dict.fromkeys(p.actions + ("mix_add",))))
    return p


def score(p, family, seed, tag):
    fit = make_stream((seed, "xf", family, tag), family, DEV_N, salt=SALT)
    tests = [make_stream((seed, "xt", family, tag, i), family, TEST_N, salt=SALT)
             for i in range(3)]
    return evaluate(p, fit, tests, family, seed, table_seed=seed + 31)["score"]


def dev_gain(p, m, family, seed):
    fit = make_stream((seed, "xd", family), family, DEV_N, salt=SALT)
    val = [make_stream((seed, "xv", family, 0), family, DEV_N, salt=SALT)]
    b = evaluate(p, fit, val, family, seed, table_seed=seed + 41)["score"]
    a = evaluate(apply(p, m), fit, val, family, seed, table_seed=seed + 41)["score"]
    return a - b


def selective(base, ms, family, seed, threshold=0.0):
    p = base
    kept, rejected = [], []
    for m in sorted(ms, key=lambda m: -dev_gain(p, m, family, seed)):
        g = dev_gain(p, m, family, seed)
        if g > threshold:
            p = apply(p, m)
            kept.append({"mechanism": m, "gain": g})
        else:
            rejected.append({"mechanism": m, "gain": g})
    return p, kept, rejected


def _fresh_main(seed):
    r = run_chain(seed, "A", 5, 16, ArmConfig("TRANSFER_SOURCE"), salt=SALT,
                  dev_n=DEV_N, test_n=TEST_N)
    return {"seed": seed, "final_policy": pol_dict(r["policy"])}


def main():
    raw_path = ROOT / "artifacts" / "ksr66" / "ksr66_raw_results.json"
    if raw_path.exists():
        raw = json.loads(raw_path.read_text())
    else:
        import multiprocessing as mp
        from concurrent.futures import ProcessPoolExecutor
        ctx = mp.get_context("fork")
        with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
            raw = {"main": list(ex.map(_fresh_main, range(8)))}
    rows = []
    for m in raw["main"][:12]:
        seed = m["seed"]
        full = pol_from(m["final_policy"])
        ms = mechanisms(full)
        for fam in ("B", "C"):
            base = score(START_POLICY, fam, seed, f"base-{fam}")
            full_score = score(full, fam, seed, f"full-{fam}")
            rng = random.Random(f"rand|{seed}|{fam}")
            rp = START_POLICY
            for mech in rng.sample(ms, min(len(ms), max(1, len(ms) // 2))):
                rp = apply(rp, mech)
            rand_score = score(rp, fam, seed, f"rand-{fam}")
            # Performance-only uses source-family A gains.
            p, kept_a, rej_a = selective(START_POLICY, ms, "A", seed, 0.0)
            perf_score = score(p, fam, seed, f"perf-{fam}")
            # Target-context selective inheritance.
            p2, kept_t, rej_t = selective(START_POLICY, ms, fam, seed, 0.0)
            sel_score = score(p2, fam, seed, f"sel-{fam}")
            # Cost-aware: require a larger target gain per mechanism.
            p3, kept_c, rej_c = selective(START_POLICY, ms, fam, seed, 0.02)
            cost_score = score(p3, fam, seed, f"cost-{fam}")
            rows.append({"seed": seed, "family": fam,
                         "NO_INHERITANCE": base, "FULL_INHERITANCE": full_score,
                         "RANDOM_INHERITANCE": rand_score,
                         "PERFORMANCE_ONLY": perf_score,
                         "CONTEXT_AWARE_SELECTIVE": sel_score,
                         "COST_AWARE_SELECTIVE": cost_score,
                         "mechanisms_total": len(ms),
                         "kept_target": len(kept_t), "rejected_target": len(rej_t),
                         "kept_source": len(kept_a), "rejected_source": len(rej_a),
                         "kept_cost": len(kept_c), "rejected_cost": len(rej_c),
                         "negative_transfer_full": full_score < base,
                         "negative_transfer_random": rand_score < base})
    # Paired contrasts.
    def col(k):
        return [r[k] for r in rows]
    contrasts = {}
    for k in ("FULL_INHERITANCE", "RANDOM_INHERITANCE", "PERFORMANCE_ONLY",
              "COST_AWARE_SELECTIVE"):
        st = paired(col("CONTEXT_AWARE_SELECTIVE"), col(k))
        contrasts[f"CONTEXT_AWARE_vs_{k}"] = {
            "n": st["n"], "mean_diff": st["mean_diff"], "ci95": st["ci95"],
            "mde80": st["mde80"], "p": st["p"],
            "status": ("CONFIRMED" if st["mean_diff"] >= 0.05 and st["ci95"][0] > 0
                       and st["mde80"] <= 0.05 else
                       "SIGNIFICANT_BELOW_SESOI" if st["p"] < 0.05 and st["mean_diff"] > 0
                       else "NEGATIVE" if st["ci95"][1] < 0 and st["mean_diff"] <= -0.05
                       else "INFORMATIVE_NULL" if st["ci95"][0] >= -0.05 and st["ci95"][1] <= 0.05
                       else "INCONCLUSIVE")}
    doc = {"schema": "cain42.ksr68.transfer_analysis.v1",
           "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
           "design": {"seeds": len({r['seed'] for r in rows}), "families": ["B", "C"],
                      "dev_steps": DEV_N, "test_steps": TEST_N},
           "rows": rows, "contrasts": contrasts,
           "negative_transfer": {
               "full_inheritance_harm_rate": sum(r["negative_transfer_full"] for r in rows) / len(rows),
               "random_inheritance_harm_rate": sum(r["negative_transfer_random"] for r in rows) / len(rows),
           }}
    (OUT / "transfer_analysis.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    (OUT / "negative_transfer_registry.json").write_text(json.dumps({
        "schema": "cain42.ksr68.negative_transfer_registry.v1",
        "status_line": doc["status_line"],
        "entries": [{"study": "KSR-66", "mechanism": "cross-family inheritance",
                     "finding": "full inheritance can reduce target capability",
                     "evidence": "artifacts/ksr68/transfer_analysis.json"}],
        "measured_harm_rate": doc["negative_transfer"],
    }, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"contrasts": contrasts,
                      "negative_transfer": doc["negative_transfer"]}, indent=1))


if __name__ == "__main__":
    main()
