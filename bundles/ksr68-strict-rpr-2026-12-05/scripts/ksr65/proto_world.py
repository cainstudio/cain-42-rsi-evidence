#!/usr/bin/env python3
"""KSR-65 prototype: unified regime-program-representation world.

Pilot only. Not evidence. Used to check signal separation and runtime before the
preregistered confirmatory run.
"""
from __future__ import annotations
import math, random, statistics

OPS = ("breadth", "depth", "two_stage", "restart")
NEW = ("mix", "add", "mix_add")
ALL = OPS + NEW
# ground-truth reward table (agent never reads this)
R = {
    0: {"breadth": .80, "depth": .25, "two_stage": .35, "restart": .30, "mix": .40, "add": .45, "mix_add": .50},
    1: {"breadth": .25, "depth": .80, "two_stage": .35, "restart": .30, "mix": .40, "add": .45, "mix_add": .50},
    2: {"breadth": .30, "depth": .30, "two_stage": .35, "restart": .30, "mix": .85, "add": .45, "mix_add": .55},
    3: {"breadth": .30, "depth": .30, "two_stage": .40, "restart": .35, "mix": .45, "add": .90, "mix_add": .60},
    4: {"breadth": .35, "depth": .35, "two_stage": .40, "restart": .40, "mix": .50, "add": .55, "mix_add": .95},
}
SIG = 0.04


def block_of(z, variant=1):
    if variant == 1:
        return {0: "linear", 1: "pair", 2: "cubic", 3: "diff", 4: "composite"}[z]
    return {0: "pair", 1: "cubic", 2: "diff", 3: "linear", 4: "composite"}[z]


def make_stream(seed, n=240, variant=1, switch=0.06, n_reg=4):
    rng = random.Random(f"ksr65|{seed}|{variant}|{switch}|{n_reg}")
    z = rng.randrange(n_reg)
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
        elif b == "composite":
            x[0] += s; x[1] += s; x[2] += s; x[3] += s
        out.append((z, x))
    return out


def blockscores(x):
    return {
        "linear": abs(x[0] + x[1]),
        "pair": abs(x[2] * x[3]),
        "cubic": abs(x[4] * x[5] * x[6]),
        "diff": abs(x[7] - x[8]),
        "composite": abs(x[0] + x[1]) + abs(x[2] * x[3]),
    }


def fit_gauss(stream, block, n_reg):
    # fit per-regime mean/var of the block's features
    dims = {"linear": [0, 1], "pair": [2, 3], "cubic": [4, 5, 6],
            "diff": [7, 8], "composite": [0, 1, 2, 3]}[block]
    by = {z: [] for z in range(n_reg)}
    for z, x in stream:
        by[z].append([x[i] for i in dims])
    models = {}
    for z, rows in by.items():
        if not rows:
            continue
        mus = [statistics.mean(r[j] for r in rows) for j in range(len(dims))]
        var = statistics.mean(statistics.variance([r[j] for r in rows]) if len(rows) > 1 else 1.0
                              for j in range(len(dims)))
        models[z] = (mus, max(var, 1e-3))
    return models


def loglik(model, x, block):
    dims = {"linear": [0, 1], "pair": [2, 3], "cubic": [4, 5, 6],
            "diff": [7, 8], "composite": [0, 1, 2, 3]}[block]
    mus, var = model
    return -0.5 * sum(((x[i] - m) ** 2) / var + math.log(2 * math.pi * var)
                      for i, m in zip(dims, mus))


def eval_fixed(stream, block, actions, n_reg=4, p=0.93, oracle=False, gain=0.0):
    models = fit_gauss(stream[:120], block, n_reg)
    # estimate reward per regime/action from labelled dev prefix
    est = {z: {a: [] for a in actions} for z in range(n_reg)}
    rng = random.Random(12345)
    for z, x in stream[:120]:
        for a in actions:
            est[z][a].append(R[z][a] + rng.gauss(0, SIG))
    glob = {a: statistics.mean([statistics.mean(est[z][a]) for z in range(n_reg) if est[z][a]] or [0.5]) for a in actions}
    best = {z: (max(actions, key=lambda a: statistics.mean(est[z][a])) if est[z][a] else max(actions, key=lambda a: glob[a])) for z in range(n_reg)}
    post = [1 / n_reg] * n_reg
    total = 0.0
    acc = 0
    for t, (z, x) in enumerate(stream[120:]):
        lik = [loglik(models[zz], x, block) if zz in models else -1e9 for zz in range(n_reg)]
        m = max(lik)
        obs = [math.exp(l - m) for l in lik]
        s = sum(obs)
        obs = [o / s for o in obs]
        post = [(1 - p) / n_reg + p * post[zz] for zz in range(n_reg)]
        post = [post[zz] * obs[zz] for zz in range(n_reg)]
        s = sum(post)
        post = [v / s for v in post]
        zhat = max(range(n_reg), key=lambda zz: post[zz])
        a = ALL[max(range(n_reg), key=lambda zz: post[zz])] if False else best[zhat]
        if oracle:
            a = max(actions, key=lambda aa: R[z][aa])
        total += R[z][a] + gain * (a in NEW) + random.Random(f"{z}|{t}|{a}").gauss(0, SIG)
        acc += (zhat == z)
    n = len(stream) - 120
    return total / n, acc / n


if __name__ == "__main__":
    for variant in (1, 2):
        print("variant", variant)
        for block in ("linear", "pair", "cubic", "diff", "composite"):
            scores = [eval_fixed(make_stream(s, 240, variant), block, OPS, 4) for s in range(6)]
            print(f"  {block:10s} score={statistics.mean(x[0] for x in scores):.4f} acc={statistics.mean(x[1] for x in scores):.3f}")
        orc = [eval_fixed(make_stream(s, 240, variant), "linear", ALL, 4, oracle=True) for s in range(6)]
        print("  ORACLE     score=%.4f" % statistics.mean(x[0] for x in orc))
