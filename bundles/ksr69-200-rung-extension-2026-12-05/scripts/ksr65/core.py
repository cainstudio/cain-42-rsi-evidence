#!/usr/bin/env python3
"""KSR-65 core: unified regime-program-representation engine.

Branches
  A adaptation      : HMM forward filter, transition learning, change detection
  B synthesis       : action library, learned mixture/add, composition search
  C representation  : per-block generative models, dynamic routing, composite block

The world is a hidden-regime stream. Dev is an offline logged dataset with all
actions observed (declared assumption); confirmatory is online. The engine never
reads the ground-truth reward table.

New primitives are discovered by composition of already-available actions. The
canonical composed action is `compose(a,b)`. A composition receives synergy
credit only on regimes where the world's structural bonus is present; otherwise
it is the mean of its components, so most compositions are not useful.
"""
from __future__ import annotations

import math
import random
import statistics
from dataclasses import dataclass, replace

OPS = ("breadth", "depth", "two_stage", "restart")
LEARNED = ("mix", "add")
BLOCKS = ("linear", "pair", "cubic", "diff", "composite")
SIG = 0.04
SALT = ""

R = {
    0: {"breadth": .80, "depth": .25, "two_stage": .35, "restart": .30, "mix": .40, "add": .45},
    1: {"breadth": .25, "depth": .80, "two_stage": .35, "restart": .30, "mix": .40, "add": .45},
    2: {"breadth": .30, "depth": .30, "two_stage": .35, "restart": .30, "mix": .85, "add": .45},
    3: {"breadth": .30, "depth": .30, "two_stage": .40, "restart": .35, "mix": .45, "add": .90},
    4: {"breadth": .35, "depth": .35, "two_stage": .40, "restart": .40, "mix": .50, "add": .55},
}
DIMS = {"linear": [0, 1], "pair": [2, 3], "cubic": [4, 5, 6],
        "diff": [7, 8], "composite": list(range(9))}
SYNERGY = (4, frozenset({"mix", "add"}), 0.95)


def _split_top(inner: str):
    depth = 0
    for i, ch in enumerate(inner):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            return inner[:i], inner[i + 1:]
    raise ValueError(f"bad composition: {inner}")


def action_reward(z: int, a: str) -> float:
    """Ground-truth mean reward. Compositions are means, except the synergy pair."""
    if a.startswith("compose(") and a.endswith(")"):
        x, y = _split_top(a[len("compose("):-1])
        if z == SYNERGY[0] and frozenset({x, y}) == SYNERGY[1]:
            return SYNERGY[2]
        return 0.5 * (action_reward(z, x) + action_reward(z, y))
    return R[z].get(a, 0.30)


def compose(a: str, b: str) -> str:
    x, y = sorted((a, b))
    return f"compose({x},{y})"


def block_of(z: int, variant: int) -> str:
    if variant == 1:
        return {0: "linear", 1: "pair", 2: "cubic", 3: "diff", 4: "composite"}[z]
    if variant == 2:
        return {0: "pair", 1: "cubic", 2: "diff", 3: "linear", 4: "composite"}[z]
    if variant == 3:
        return {0: "composite", 1: "linear", 2: "pair", 3: "cubic", 4: "diff"}[z]
    return {0: "diff", 1: "composite", 2: "linear", 3: "pair", 4: "cubic"}[z]


def make_stream(seed, n=300, variant=1, switch=0.06, n_reg=4, start=None, salt=None):
    s = SALT if salt is None else salt
    rng = random.Random(f"{s}|ksr65|{seed}|{variant}|{switch}|{n_reg}|{start}")
    z = rng.randrange(n_reg) if start is None else start
    out = []
    for t in range(n):
        if t and rng.random() < switch:
            z = rng.randrange(n_reg)
        x = [rng.gauss(0, 1) for _ in range(9)]
        b = block_of(z, variant)
        s = 1.15
        if b == "linear":
            x[0] += s; x[1] += s
        elif b == "pair":
            x[2] += s; x[3] += s
        elif b == "cubic":
            x[4] += s; x[5] += s; x[6] += s
        elif b == "diff":
            x[7] += s; x[8] -= s
        else:
            for i in (0, 1, 2, 3):
                x[i] += s
        out.append((z, x))
    return out


def fit_gauss(stream, block, n_reg):
    dims = DIMS[block]
    by = {z: [] for z in range(n_reg)}
    for z, x in stream:
        by[z].append([x[i] for i in dims])
    models = {}
    for z, rows in by.items():
        if not rows:
            continue
        mus = [statistics.mean(r[j] for r in rows) for j in range(len(dims))]
        var = statistics.mean(
            statistics.variance([r[j] for r in rows]) if len(rows) > 1 else 1.0
            for j in range(len(dims)))
        models[z] = (mus, max(var, 1e-3))
    return models


def loglik(model, x, block):
    mus, var = model
    return -0.5 * sum(((x[i] - m) ** 2) / var + math.log(2 * math.pi * var)
                      for i, m in zip(DIMS[block], mus))


@dataclass
class Policy:
    actions: tuple = OPS
    blocks: tuple = BLOCKS
    router: str = "fixed"
    fixed_block: str = "linear"
    transition_p: float = 0.90
    use_change: bool = False
    change_threshold: float = 0.02
    online_table: bool = False
    meta_allocation: bool = False
    discovered: tuple = ()

    def clone(self, **kw):
        return replace(self, **kw)


def fit_reward_table(stream, actions, n_reg, seed=0):
    rng = random.Random(f"ksr65-table|{seed}")
    obs = {(z, a): [] for z in range(n_reg) for a in actions}
    for z, _ in stream:
        for a in actions:
            obs[(z, a)].append(action_reward(z, a) + rng.gauss(0, SIG))
    table = {}
    for z in range(n_reg):
        table[z] = {a: (statistics.mean(obs[(z, a)]) if obs[(z, a)] else 0.5)
                    for a in actions}
    return table


def fit_policy(stream, policy: Policy, n_reg, table_seed=0):
    models = {b: fit_gauss(stream, b, n_reg) for b in BLOCKS}
    table = fit_reward_table(stream, policy.actions, n_reg, table_seed)
    return models, table


def _emission_logliks(policy, models, x, n_reg):
    """Per-regime log-likelihood under the policy's representation.

    fixed     : one block
    dynamic   : the block with the highest max-likelihood
    ensemble  : per-regime max over all available blocks (representation ensemble)
    """
    if policy.router == "ensemble":
        acc = [0.0] * n_reg
        used = 0
        for b in policy.blocks:
            if not models[b]:
                continue
            lik = [loglik(models[b][z], x, b) if z in models[b] else -1e9
                   for z in range(n_reg)]
            obs = _normalise(lik)
            for z in range(n_reg):
                acc[z] += obs[z]
            used += 1
        if not used:
            return [0.0] * n_reg, "ensemble"
        obs = [v / used for v in acc]
        return [math.log(max(v, 1e-12)) for v in obs], "ensemble"
    block = policy.fixed_block
    if policy.router == "dynamic":
        best_b, best_m = policy.fixed_block, -1e18
        for b in policy.blocks:
            if not models[b]:
                continue
            m = max(loglik(models[b][zz], x, b) for zz in models[b])
            if m > best_m:
                best_b, best_m = b, m
        block = best_b
    lik = [loglik(models[block][zz], x, block) if zz in models[block] else -1e9
           for zz in range(n_reg)]
    return lik, block


def _normalise(lik):
    m = max(lik)
    obs = [math.exp(l - m) for l in lik]
    s = sum(obs)
    return [o / s for o in obs]


def run_policy(policy: Policy, stream, models, table, n_reg, fit_len=0):
    post = [1.0 / n_reg] * n_reg
    total = 0.0
    acc = 0
    chosen = []
    online = {z: {a: [table[z][a]] for a in policy.actions} for z in range(n_reg)}
    for t, (z, x) in enumerate(stream):
        if t < fit_len:
            continue
        lik, block = _emission_logliks(policy, models, x, n_reg)
        obs = _normalise(lik)
        if policy.use_change and max(lik) < policy.change_threshold:
            post = [1.0 / n_reg] * n_reg
        p = policy.transition_p
        prior = [(1 - p) / n_reg + p * post[zz] for zz in range(n_reg)]
        post = [prior[zz] * obs[zz] for zz in range(n_reg)]
        s = sum(post)
        post = [v / s for v in post] if s else [1.0 / n_reg] * n_reg
        zhat = max(range(n_reg), key=lambda zz: post[zz])
        best_a, best_v = None, -1e18
        for a in policy.actions:
            if policy.online_table:
                v = sum(post[zz] * statistics.mean(online[zz][a]) for zz in range(n_reg))
            else:
                v = sum(post[zz] * table[zz][a] for zz in range(n_reg))
            if v > best_v:
                best_a, best_v = a, v
        r = action_reward(z, best_a) + random.Random(f"ksr65-reward|{z}|{t}|{best_a}").gauss(0, SIG)
        total += r
        acc += (zhat == z)
        chosen.append((z, zhat, best_a))
        if policy.online_table:
            for zz in range(n_reg):
                if post[zz] > 0.2:
                    online[zz][best_a].append(r)
    n = len(stream) - fit_len
    return {"score": total / n, "accuracy": acc / n, "chosen": chosen}


def per_mission_rewards(policy, stream, n_reg, table_seed, fit_len):
    models, table = fit_policy(stream[:fit_len], policy, n_reg, table_seed)
    post = [1.0 / n_reg] * n_reg
    out = []
    for t, (z, x) in enumerate(stream):
        if t < fit_len:
            continue
        lik, block = _emission_logliks(policy, models, x, n_reg)
        obs = _normalise(lik)
        if policy.use_change and max(lik) < policy.change_threshold:
            post = [1.0 / n_reg] * n_reg
        p = policy.transition_p
        prior = [(1 - p) / n_reg + p * post[zz] for zz in range(n_reg)]
        post = [prior[zz] * obs[zz] for zz in range(n_reg)]
        s = sum(post)
        post = [v / s for v in post]
        best_a = max(policy.actions,
                     key=lambda a: sum(post[zz] * table[zz][a] for zz in range(n_reg)))
        out.append(action_reward(z, best_a) +
                   random.Random(f"ksr65-reward|{z}|{t}|{best_a}").gauss(0, SIG))
    return out


# ---------- candidate mechanisms --------------------------------------------
def _cand(branch, name, fn):
    return (branch, name, fn)


def candidates(policy: Policy, n_reg: int):
    out = []

    def add_action(a):
        def fn(p):
            return p.clone(
                actions=tuple(dict.fromkeys(p.actions + (a,))),
                discovered=tuple(dict.fromkeys(p.discovered + (a,))))
        return fn

    def add_block(b):
        def fn(p):
            return p.clone(
                blocks=tuple(dict.fromkeys(p.blocks + (b,))),
                discovered=tuple(dict.fromkeys(p.discovered + (b,))))
        return fn

    def set_router():
        def fn(p):
            return p.clone(router="dynamic", blocks=tuple(BLOCKS),
                           discovered=tuple(dict.fromkeys(p.discovered + ("router",))))
        return fn

    def set_fixed(b):
        def fn(p):
            return p.clone(fixed_block=b,
                           discovered=tuple(dict.fromkeys(p.discovered + (f"rep:{b}",))))
        return fn

    def set_trans(v):
        def fn(p):
            return p.clone(transition_p=v,
                           discovered=tuple(dict.fromkeys(p.discovered + (f"p:{v}",))))
        return fn

    def set_change(v):
        def fn(p):
            return p.clone(use_change=True, change_threshold=v,
                           discovered=tuple(dict.fromkeys(p.discovered + (f"change:{v}",))))
        return fn

    def set_online():
        def fn(p):
            return p.clone(online_table=True,
                           discovered=tuple(dict.fromkeys(p.discovered + ("online",))))
        return fn

    for a in LEARNED:
        if a not in policy.actions:
            out.append(("B", f"learn:{a}", add_action(a)))
    learned = [a for a in policy.actions if a in LEARNED or a.startswith("compose(")]
    for i, a in enumerate(learned):
        for b in learned[i + 1:]:
            c = compose(a, b)
            if c not in policy.actions:
                out.append(("B", f"compose:{c}", add_action(c)))
    for b in BLOCKS:
        if b not in policy.blocks:
            out.append(("C", f"block:{b}", add_block(b)))
    if policy.router != "dynamic":
        out.append(("C", "router:dynamic", set_router()))
    if policy.router != "ensemble":
        def set_ensemble():
            def fn(p):
                return p.clone(router="ensemble", blocks=tuple(BLOCKS),
                               discovered=tuple(dict.fromkeys(p.discovered + ("ensemble",))))
            return fn
        out.append(("C", "router:ensemble", set_ensemble()))
    for b in BLOCKS:
        if policy.fixed_block != b:
            out.append(("C", f"fixed_block:{b}", set_fixed(b)))
    for v in (0.85, 0.90, 0.93, 0.96, 0.99):
        if abs(policy.transition_p - v) > 1e-9:
            out.append(("A", f"transition:{v}", set_trans(v)))
    for v in (-0.05, 0.0, 0.05, 0.10):
        if not policy.use_change or abs(policy.change_threshold - v) > 1e-9:
            out.append(("A", f"change:{v}", set_change(v)))
    if not policy.online_table:
        out.append(("A", "online_table", set_online()))
    return out
