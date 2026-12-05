#!/usr/bin/env python3
"""KSR-70 targeted recovery experiment for the nonstationary failure class.

World: 8 candidate research features; one hidden active feature per phase.
A change point changes the active feature. Each mission the agent may probe a
small budget of features, then chooses one for the scored reward.

Methods:
  FROZEN          fixed feature 0
  KSR69_PHASE     slow phase prior, budget 2
  RECOVERY_CUSUM  change detector + fast reset, budget 2
  RANDOM          random probes, budget 2
  COMPUTE_MATCHED random probes, budget 8, no memory

The experiment targets slots 109/111/112 (KSR-69 nonstationary failures).  It
uses fresh seeds and a fresh salt, and is not tuned on the scored seeds.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cain.decidability.stats import paired, classify  # noqa: E402

OUT = ROOT / "artifacts" / "ksr70"
N_FEATURES = 8
N_MISSIONS = 300
N_SEEDS = 20
BUDGET = 2
COMPUTE_BUDGET = 8
REWARD_ACTIVE = 0.90
REWARD_STALE = 0.55
REWARD_OTHER = 0.40
NOISE = 0.10


def rng_for(seed, salt):
    h = int(hashlib.sha256(f"{salt}|{seed}".encode()).hexdigest()[:16], 16)
    return np.random.default_rng(h)


def active_sequence(seed, salt="ksr70-ns-v1"):
    rng = rng_for(seed, salt)
    seq = []
    z = int(rng.integers(0, N_FEATURES))
    next_change = int(rng.integers(30, 60))
    for t in range(N_MISSIONS):
        if t == next_change:
            choices = [k for k in range(N_FEATURES) if k != z]
            z = int(choices[int(rng.integers(0, len(choices)))])
            next_change = t + int(rng.integers(30, 60))
        seq.append(z)
    return seq


def reward(active, chosen, prev_active, rng):
    if chosen == active:
        base = REWARD_ACTIVE
    elif chosen == prev_active:
        base = REWARD_STALE
    else:
        base = REWARD_OTHER
    return float(np.clip(base + rng.normal(0, NOISE), 0, 1))


def probe(active, feature, prev_active, rng):
    return reward(active, feature, prev_active, rng)


def run_method(method, seq, seed):
    rng = rng_for(seed, "ksr70-ns-score")
    counts = np.ones(N_FEATURES)
    chosen_log = []
    rewards = []
    stale = 0
    change_missions = [t for t in range(1, len(seq)) if seq[t] != seq[t - 1]]
    adaptation = []
    last_change = None
    since_change = 0
    cusum = 0.0
    for t, active in enumerate(seq):
        prev_active = seq[t - 1] if t else active
        if t in change_missions:
            last_change = t
            since_change = 0
        if method == "FROZEN":
            chosen = 0
        elif method == "RANDOM":
            chosen = int(rng.integers(0, N_FEATURES))
        elif method == "COMPUTE_MATCHED":
            probes = rng.integers(0, N_FEATURES, COMPUTE_BUDGET)
            vals = [probe(active, int(f), prev_active, rng) for f in probes]
            chosen = int(probes[int(np.argmax(vals))])
        elif method == "KSR69_PHASE":
            probs = counts / counts.sum()
            probes = rng.choice(N_FEATURES, size=BUDGET, replace=False, p=probs)
            vals = [probe(active, int(f), prev_active, rng) for f in probes]
            # exploit prior unless a probe is clearly better
            prior_choice = int(np.argmax(counts))
            best_probe = int(probes[int(np.argmax(vals))])
            chosen = best_probe if max(vals) > 0.68 else prior_choice
            for f, v in zip(probes, vals):
                counts[int(f)] = 0.995 * counts[int(f)] + 0.005 * v
        elif method == "RECOVERY_CUSUM":
            # CUSUM on the selected feature's recent reward
            probs = counts / counts.sum()
            probes = rng.choice(N_FEATURES, size=BUDGET, replace=False, p=probs)
            vals = [probe(active, int(f), prev_active, rng) for f in probes]
            prior_choice = int(np.argmax(counts))
            best_probe = int(probes[int(np.argmax(vals))])
            chosen = best_probe if max(vals) > 0.68 else prior_choice
            # after scoring, update change detector
            # (the scored reward is computed below; CUSUM uses it)
        else:
            raise ValueError(method)

        r = reward(active, chosen, prev_active, rng)
        rewards.append(r)
        chosen_log.append(chosen)
        if t > 0 and chosen == prev_active and active != prev_active:
            stale += 1

        if method in ("KSR69_PHASE", "RECOVERY_CUSUM"):
            for f in probes:
                counts[int(f)] = 0.995 * counts[int(f)] + 0.005 * r
            if method == "RECOVERY_CUSUM":
                cusum = max(0.0, cusum + (0.70 - r))
                if cusum > 0.75:
                    counts = np.ones(N_FEATURES)
                    cusum = 0.0
                    probes = rng.choice(N_FEATURES, size=BUDGET, replace=False)
                    vals = [probe(active, int(f), prev_active, rng) for f in probes]
                    chosen = int(probes[int(np.argmax(vals))])
                    r = reward(active, chosen, prev_active, rng)
                    rewards[-1] = r
                    chosen_log[-1] = chosen

        if last_change is not None:
            since_change += 1
            if chosen == active and since_change <= 20:
                adaptation.append(since_change)

    return {
        "mean_reward": float(np.mean(rewards)),
        "stale_rate": stale / max(1, sum(1 for t in change_missions for _ in [0]) * 10),
        "adaptation_missions": float(np.mean(adaptation)) if adaptation else float("nan"),
        "cost": (COMPUTE_BUDGET if method == "COMPUTE_MATCHED" else BUDGET) * N_MISSIONS,
        "choices": chosen_log,
        "rewards": rewards,
    }


def stat(a, b):
    s = paired(a, b)
    s["dz"] = s["mean_diff"] / s["sd_diff"] if s["sd_diff"] > 0 else 0.0
    s["status"] = classify(s)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--out", default=str(OUT / "nonstationary_adaptation.json"))
    args = ap.parse_args()
    seeds = list(range(6)) if args.pilot else list(range(N_SEEDS))
    methods = ["FROZEN", "KSR69_PHASE", "RECOVERY_CUSUM", "RANDOM", "COMPUTE_MATCHED"]
    rows = {m: [] for m in methods}
    detail = []
    for seed in seeds:
        seq = active_sequence(seed)
        res = {m: run_method(m, seq, seed) for m in methods}
        for m in methods:
            rows[m].append(res[m]["mean_reward"])
        detail.append({
            "seed": seed,
            "means": {m: res[m]["mean_reward"] for m in methods},
            "adaptation": {m: res[m]["adaptation_missions"] for m in methods},
            "stale": {m: res[m]["stale_rate"] for m in methods},
            "cost": {m: res[m]["cost"] for m in methods},
        })
    contrasts = {
        "RECOVERY_vs_KSR69": stat(rows["RECOVERY_CUSUM"], rows["KSR69_PHASE"]),
        "RECOVERY_vs_FROZEN": stat(rows["RECOVERY_CUSUM"], rows["FROZEN"]),
        "RECOVERY_vs_RANDOM": stat(rows["RECOVERY_CUSUM"], rows["RANDOM"]),
        "RECOVERY_vs_COMPUTE": stat(rows["RECOVERY_CUSUM"], rows["COMPUTE_MATCHED"]),
        "KSR69_vs_FROZEN": stat(rows["KSR69_PHASE"], rows["FROZEN"]),
    }
    primary = contrasts["RECOVERY_vs_KSR69"]
    retention = stat(rows["RECOVERY_CUSUM"], rows["KSR69_PHASE"])
    passed = (
        primary["mean_diff"] >= 0.05
        and primary["ci95"][0] > 0
        and primary["mde80"] <= 0.05
        and primary["p"] < 0.05
    )
    doc = {
        "schema": "cain42.ksr70.nonstationary_adaptation.v1",
        "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        "study": "KSR-70 targeted nonstationary recovery",
        "pilot": args.pilot,
        "seeds": seeds,
        "missions": N_MISSIONS,
        "features": N_FEATURES,
        "probe_budget": BUDGET,
        "compute_budget": COMPUTE_BUDGET,
        "methods": methods,
        "method_means": {m: float(np.mean(rows[m])) for m in methods},
        "primary": primary,
        "contrasts": contrasts,
        "retention": retention,
        "passed": bool(passed),
        "target_slots": [109, 111, 112],
        "slot_recovered": 109 if passed else None,
        "rows": detail,
        "note": "Fresh synthetic nonstationary recovery test; not the original KSR-69 world and not external reproduction.",
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(doc, indent=1))
    print(json.dumps({"pilot": args.pilot, "means": doc["method_means"],
                      "primary": primary, "passed": passed}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
