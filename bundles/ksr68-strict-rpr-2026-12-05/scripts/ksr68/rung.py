#!/usr/bin/env python3
"""KSR-68 rung engine: strict, cost-adjusted, negative-transfer-guarded compounding.

A rung is EARNED only if:
  1. the parent is the last validated policy;
  2. the candidate beats the parent on the current family on a FRESH confirmatory
     salt with mean gain >= 0.05 and CI lower > 0;
  3. every retention family loses <= 0.01 on a fresh salt;
  4. the gain pays for the search: gain per 1000 candidate-mission evaluations
     >= 0.01 (unless the NO_COST arm is being run);
  5. the rung records its mechanism, cost and evidence.

If any criterion fails, the rung is UNEARNED and the chain rolls back to the
parent. The next rung uses fresh data. A failed rung is preserved.

The second-order improver selects a discovery STRATEGY (not just a branch
weight). It is judged only by downstream earned rungs and gain per cost.
"""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr65"))
import core
from core import Policy, OPS, LEARNED, BLOCKS, make_stream, action_reward, compose
import run as k65
from cain.decidability.stats import paired

SESOI = 0.05
MIN_RETENTION = 0.01
MIN_GAIN_PER_1K = 0.01
BUDGET = 8
FIT = 80
VAL = 80
CONF = 160
RET = 60
NREG = {1: 4, 2: 5, 3: 5, 4: 5}
STRATEGIES = ("GREEDY", "REP_FIRST", "SYNTH_FIRST", "COMPOSE_FIRST", "RANDOM")


def policy_from_spec(spec: dict) -> Policy:
    return Policy(actions=tuple(spec["actions"]), blocks=tuple(spec.get("blocks", BLOCKS)),
                  router=spec.get("router", "fixed"), fixed_block=spec.get("fixed_block", "linear"),
                  transition_p=spec.get("p", spec.get("transition_p", 0.90)),
                  use_change=spec.get("change", spec.get("use_change", False)),
                  change_threshold=spec.get("change_threshold", 0.02),
                  online_table=spec.get("online", spec.get("online_table", False)),
                  discovered=tuple(spec.get("discovered", [])))


def eval_family(policy: Policy, family: int, seed, salt, n_fit=FIT, n_val=VAL, ts=0):
    nreg = NREG[family]
    fit = make_stream(f"ksr68-{seed}-{family}-fit", n_fit, family, n_reg=nreg, salt=salt)
    val = make_stream(f"ksr68-{seed}-{family}-val", n_val, family, n_reg=nreg, salt=salt)
    return k65.eval_on(policy, fit, val, nreg, ts)["score"]


def confirm_rewards(policy: Policy, family: int, seed, salt, ts=0):
    nreg = NREG[family]
    fit = make_stream(f"ksr68-{seed}-{family}-conf-fit", FIT, family, n_reg=nreg, salt=salt)
    test = make_stream(f"ksr68-{seed}-{family}-conf-test", CONF, family, n_reg=nreg, salt=salt)
    return k65.per_mission_rewards(policy, fit + test, nreg, ts, len(fit))


def order_candidates(cands, strategy, rng):
    if strategy == "RANDOM":
        out = list(cands)
        rng.shuffle(out)
        return out
    if strategy == "REP_FIRST":
        return sorted(cands, key=lambda c: (0 if c[0] == "C" else 1, c[1]))
    if strategy == "SYNTH_FIRST":
        return sorted(cands, key=lambda c: (0 if c[0] == "B" else 1, c[1]))
    if strategy == "COMPOSE_FIRST":
        return sorted(cands, key=lambda c: (0 if "compose:" in c[1] else 1, c[1]))
    return list(cands)


@dataclass
class Meta:
    alpha: dict
    beta: dict

    @classmethod
    def fresh(cls):
        return cls({s: 1.0 for s in STRATEGIES}, {s: 1.0 for s in STRATEGIES})

    def choose(self, rng):
        best, best_v = None, -1.0
        for s in STRATEGIES:
            v = rng.betavariate(self.alpha[s], self.beta[s])
            if v > best_v:
                best, best_v = s, v
        return best

    def update(self, strategy, earned):
        if earned:
            self.alpha[strategy] += 1.0
        else:
            self.beta[strategy] += 1.0


def attempt_rung(parent: Policy, current_family: int, retention: list, seed,
                 dev_salt: str, conf_salt: str, strategy: str, guards=True, cost_gate=True):
    rng = random.Random(f"ksr68-cand|{seed}|{current_family}|{strategy}")
    parent_cur = eval_family(parent, current_family, seed, dev_salt, ts=7000 + seed)
    parent_ret = {f: eval_family(parent, f, seed, dev_salt, ts=7000 + seed) for f in retention}
    cands = order_candidates(core.candidates(parent, NREG[current_family]), strategy, rng)[:BUDGET]
    rows, best = [], None
    for i, (branch, name, fn) in enumerate(cands):
        c = fn(parent)
        cur = eval_family(c, current_family, seed, dev_salt, ts=7000 + seed)
        ret = {f: eval_family(c, f, seed, dev_salt, ts=7000 + seed) for f in retention}
        loss = max((parent_ret[f] - ret[f] for f in retention), default=0.0)
        gain = cur - parent_cur
        row = {"branch": branch, "name": name, "gain_dev": gain, "retention_loss_dev": loss,
               "policy": c}
        rows.append(row)
        if gain >= SESOI and (not guards or loss <= MIN_RETENTION):
            if best is None or gain > best["gain_dev"]:
                best = row
    if best is None:
        return {"earned": False, "reasons": ["no_candidate_met_dev_gain_or_retention"],
                "strategy": strategy, "rows": rows, "parent": parent, "candidate": None,
                "current_family": current_family, "dev_gain": 0.0,
                "fresh_gain": 0.0, "fresh_ci": [0.0, 0.0],
                "retention_loss_fresh": 0.0, "cost_units": len(cands),
                "gain_per_1k": 0.0, "mechanism": None}
    # fresh-salt replication
    pc = confirm_rewards(parent, current_family, seed, conf_salt, ts=8000 + seed)
    cc = confirm_rewards(best["policy"], current_family, seed, conf_salt, ts=8000 + seed)
    st = paired(cc, pc)
    fresh_gain = st["mean_diff"]
    # fresh retention
    ret_fresh = {}
    for f in retention:
        pr = confirm_rewards(parent, f, seed, conf_salt, ts=8000 + seed)
        cr = confirm_rewards(best["policy"], f, seed, conf_salt, ts=8000 + seed)
        ret_fresh[f] = statistics.mean(pr) - statistics.mean(cr)
    ret_loss = max(ret_fresh.values(), default=0.0)
    cost_units = len(cands) * (VAL + len(retention) * RET)
    gain_per_1k = fresh_gain / cost_units * 1000 if cost_units else 0.0
    reasons = []
    if fresh_gain < SESOI:
        reasons.append("fresh_gain_below_sesoi")
    if st["ci95"][0] <= 0:
        reasons.append("fresh_ci_includes_zero")
    if guards and ret_loss > MIN_RETENTION:
        reasons.append("negative_transfer")
    if cost_gate and gain_per_1k < MIN_GAIN_PER_1K:
        reasons.append("cost_gate")
    earned = not reasons
    return {"earned": earned, "reasons": reasons, "strategy": strategy,
            "rows": rows, "parent": parent, "candidate": best["policy"],
            "current_family": current_family, "dev_gain": best["gain_dev"],
            "fresh_gain": fresh_gain, "fresh_ci": st["ci95"], "fresh_p": st["p"],
            "retention_loss_fresh": ret_loss, "retention_fresh": ret_fresh,
            "cost_units": cost_units, "gain_per_1k": gain_per_1k,
            "mechanism": best["name"]}


def run_lineage(seed, families, arm, campaign_salt):
    """Return rung records and the final portfolio policy."""
    parent = policy_from_spec(json.loads((ROOT / "artifacts" / "ksr68_strict" / "baseline_policy.json").read_text()))
    retention = []
    meta = Meta.fresh()
    rng = random.Random(f"ksr68-meta|{seed}|{arm}")
    records = []
    for rung, family in enumerate(families, start=1):
        if arm == "STATIC":
            strategy = "GREEDY"
        elif arm == "RANDOM":
            strategy = rng.choice(STRATEGIES)
        else:
            strategy = meta.choose(rng)
        guards = arm != "NO_GUARD"
        cost_gate = arm != "NO_COST"
        dev_salt = f"{campaign_salt}|{seed}|{rung}|dev"
        conf_salt = f"{campaign_salt}|{seed}|{rung}|conf"
        rec = attempt_rung(parent, family, retention, seed, dev_salt, conf_salt,
                           strategy, guards, cost_gate)
        rec.update({"rung": rung + 1, "seed": seed, "arm": arm})
        records.append(rec)
        if rec["earned"]:
            parent = rec["candidate"]
            retention.append(family)
        if arm not in ("STATIC", "RANDOM"):
            meta.update(strategy, rec["earned"])
    return records, parent


def portfolio_score(policy, seed, salt):
    return {f: eval_family(policy, f, seed, salt, ts=9000 + seed) for f in (1, 2, 3, 4)}


def oracle_family(family, seed, salt):
    nreg = NREG[family]
    test = make_stream(f"ksr68-{seed}-{family}-oracle", CONF, family, n_reg=nreg, salt=salt)
    acts = OPS + LEARNED + (compose("mix", "add"),)
    tot = 0.0
    for t, (z, _) in enumerate(test):
        a = max(acts, key=lambda x: action_reward(z, x))
        tot += action_reward(z, a) + random.Random(f"ksr65-reward|{z}|{t}|{a}").gauss(0, 0.04)
    return tot / len(test)
