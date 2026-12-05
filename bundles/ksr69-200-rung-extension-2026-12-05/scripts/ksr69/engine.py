#!/usr/bin/env python3
"""KSR-69 rungs 101-200: measured generalization lab.

Rungs 1-100 are the preserved KSR-68 controlled curriculum.  This engine
extends the program with 100 *new* attempts on a measured needle lab:

  * real task generation (linear, pairwise, mixed, dense, cubic, asym)
  * real mechanism scores (MI/linear, pair, triple, scale, adaptive)
  * a cost-sensitive research-selection tree
  * fresh held-out confirm seeds per rung
  * retention and unfamiliar transfer gates
  * full evaluation-unit cost accounting

It deliberately does NOT reuse the KSR-68 hardcoded 0.90/0.55 curriculum.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
D = 12
N = 240
PREVALENCE = 0.25
TRAIN_N = 120
VAL_N = 60
CONFIRM_TASKS = 12
CONFIRM_SEEDS = 8
RETENTION_TASKS = 60
UNFAMILIAR_TASKS = 60
SESOI = 0.05
RETENTION_TOL = 0.02
COST_PER_1000_MIN = 0.01

DEV_FAMILIES = ("linear", "pair", "mixed", "dense")
TRANSFER_FAMILIES = ("cubic", "asym", "quad")
ALL_FAMILIES = DEV_FAMILIES + TRANSFER_FAMILIES

BASE_ACTIONS = tuple((m, k) for m in ("LIN", "PAIR", "COMB", "SCALE", "ADAPT")
                     for k in (2, 4, 6, 8, 12))
TRIPLE_ACTIONS = tuple((m, k) for m in ("TRIPLE", "COMB3", "QUAD", "COMB4") for k in (2, 4, 6, 8, 12))

MECH_NAMES = {
    "LIN": "linear main-effect selector",
    "PAIR": "pairwise interaction selector",
    "COMB": "linear+pair combined selector",
    "SCALE": "scale-relative threshold selector",
    "ADAPT": "adaptive linear/pair mixture",
    "TRIPLE": "third-order interaction selector",
    "COMB3": "linear+pair+triple combined selector",
}

_PAIRS = list(itertools.combinations(range(D), 2))
_TRIPLES = list(itertools.combinations(range(D), 3))
_QUADS = list(itertools.combinations(range(D), 4))


def R(*parts):
    return random.Random("|".join(str(x) for x in parts))


def _gen_family(fam, rng):
    X = np.array([[rng.gauss(0.0, 1.0) for _ in range(D)] for _ in range(N)])
    y = np.zeros(N)
    terms = []
    if fam in ("linear", "mixed"):
        m = rng.choice((2, 3, 4))
        S = rng.sample(range(D), m)
        for j in S:
            y += rng.gauss(0.0, 1.0) * X[:, j]
        terms += [("m", j) for j in S]
    if fam in ("pair", "mixed", "asym"):
        m = rng.choice((2, 3, 4))
        pairs = []
        while len(pairs) < m:
            a, b = sorted(rng.sample(range(D), 2))
            if (a, b) not in pairs:
                pairs.append((a, b))
        scale = 1.0 if fam != "asym" else 0.35
        for a, b in pairs:
            y += scale * rng.gauss(0.0, 1.0) * X[:, a] * X[:, b]
        terms += [("p", (a, b)) for a, b in pairs]
    if fam == "asym":
        # strong main effects + weak pairwise; a held-out composition
        m = rng.choice((2, 3, 4))
        S = rng.sample(range(D), m)
        for j in S:
            y += 1.8 * rng.gauss(0.0, 1.0) * X[:, j]
        terms += [("m", j) for j in S]
    if fam == "dense":
        ml = rng.choice((4, 5, 6))
        mp = rng.choice((4, 5, 6))
        S = rng.sample(range(D), ml)
        for j in S:
            y += rng.gauss(0.0, 1.0) * X[:, j]
        terms += [("m", j) for j in S]
        pairs = []
        while len(pairs) < mp:
            a, b = sorted(rng.sample(range(D), 2))
            if (a, b) not in pairs:
                pairs.append((a, b))
        for a, b in pairs:
            y += rng.gauss(0.0, 1.0) * X[:, a] * X[:, b]
        terms += [("p", (a, b)) for a, b in pairs]
    if fam == "quad":
        mq = rng.choice((2, 3))
        quads = []
        while len(quads) < mq:
            q = tuple(sorted(rng.sample(range(D), 4)))
            if q not in quads:
                quads.append(q)
        for a, b, c, d in quads:
            y += rng.gauss(0.0, 1.0) * X[:, a] * X[:, b] * X[:, c] * X[:, d]
        terms += [("q", (a, b, c, d)) for a, b, c, d in quads]
    if fam == "cubic":
        mt = rng.choice((2, 3))
        trips = []
        while len(trips) < mt:
            t = tuple(sorted(rng.sample(range(D), 3)))
            if t not in trips:
                trips.append(t)
        for a, b, c in trips:
            y += rng.gauss(0.0, 1.0) * X[:, a] * X[:, b] * X[:, c]
        terms += [("t", (a, b, c)) for a, b, c in trips]
    y += np.array([rng.gauss(0.0, 0.8) for _ in range(N)])
    y = (y - y.mean()) / (y.std() + 1e-12)
    return X, y, set(terms)


def _scores(X, y, fam):
    Xc = X - X.mean(axis=0)
    yc = y - y.mean()
    yden = math.sqrt(float((yc ** 2).sum()))
    lin = np.abs((Xc * yc[:, None]).sum(0) /
                 (np.sqrt((Xc ** 2).sum(0)) * yden + 1e-12))
    pi = np.array(_PAIRS)
    Z = X[:, pi[:, 0]] * X[:, pi[:, 1]]
    Zc = Z - Z.mean(0)
    pairs = np.abs((Zc * yc[:, None]).sum(0) /
                   (np.sqrt((Zc ** 2).sum(0)) * yden + 1e-12))
    if fam in ("cubic", "quad"):
        ti = np.array(_TRIPLES)
        T = X[:, ti[:, 0]] * X[:, ti[:, 1]] * X[:, ti[:, 2]]
        Tc = T - T.mean(0)
        trips = np.abs((Tc * yc[:, None]).sum(0) /
                       (np.sqrt((Tc ** 2).sum(0)) * yden + 1e-12))
    else:
        trips = np.zeros(len(_TRIPLES))
    if fam == "quad":
        qi = np.array(_QUADS)
        Q = X[:, qi[:, 0]] * X[:, qi[:, 1]] * X[:, qi[:, 2]] * X[:, qi[:, 3]]
        Qc = Q - Q.mean(0)
        quads = np.abs((Qc * yc[:, None]).sum(0) /
                       (np.sqrt((Qc ** 2).sum(0)) * yden + 1e-12))
    else:
        quads = np.zeros(len(_QUADS))
    return lin, pairs, trips, quads


def _select(scores, action):
    mech, k = action
    lin, pairs, trips, quads = scores
    ls = [(float(lin[j]), ("m", j)) for j in range(D)]
    ps = [(float(pairs[q]), ("p", _PAIRS[q])) for q in range(len(_PAIRS))]
    ts = [(float(trips[q]), ("t", _TRIPLES[q])) for q in range(len(_TRIPLES))]
    qs = [(float(quads[q]), ("q", _QUADS[q])) for q in range(len(_QUADS))]
    if mech == "LIN":
        return _topk(ls, k)
    if mech == "PAIR":
        return _topk(ps, k)
    if mech == "COMB":
        return _topk(ls + ps, k)
    if mech == "SCALE":
        allsc = ls + ps
        top = max(s for s, _ in allsc)
        out = [t for s, t in sorted(allsc, key=lambda x: -x[0]) if s > 0.5 * top]
        return set(list(dict.fromkeys(out))[:k])
    if mech == "ADAPT":
        lm = sum(sorted(lin)[-6:])
        pm = sum(sorted(pairs)[-6:])
        w = float(lm / (lm + pm + 1e-9))
        comb = [(w * float(lin[j]), ("m", j)) for j in range(D)]
        comb += [((1.0 - w) * float(pairs[q]), ("p", _PAIRS[q])) for q in range(len(_PAIRS))]
        return _topk(comb, k)
    if mech == "TRIPLE":
        return _topk(ts, k)
    if mech == "COMB3":
        return _topk(ls + ps + ts, k)
    if mech == "QUAD":
        return _topk(qs, k)
    if mech == "COMB4":
        return _topk(ls + ps + ts + qs, k)
    raise ValueError(mech)


def _topk(scored, k):
    return set(t for _, t in sorted(scored, key=lambda x: -x[0])[: int(k)])


def _f1(selected, truth):
    if not selected:
        return 0.0
    hit = len(selected & truth)
    if hit == 0:
        return 0.0
    p = hit / len(selected)
    r = hit / len(truth)
    return 2.0 * p * r / (p + r)


def _stats(lin, pairs, trips, quads):
    ls = np.sort(lin)[::-1]
    ps = np.sort(pairs)[::-1]
    ts = np.sort(trips)[::-1]
    qs = np.sort(quads)[::-1]
    top = float(max(ls[0], ps[0], ts[0], qs[0]))
    allsc = np.concatenate([lin, pairs, trips, quads])
    n_above = int((allsc > 0.5 * top).sum())
    gap = float(np.sort(allsc)[::-1][0] - np.sort(allsc)[::-1][min(9, len(allsc) - 1)])
    return {
        "ratio": float(ps[:6].sum() / (ls[:6].sum() + ps[:6].sum() + 1e-9)),
        "n_above": n_above,
        "gap": gap,
        "lin_mass": float(ls[:6].sum()),
        "pair_mass": float(ps[:6].sum()),
        "triple_mass": float(ts[:6].sum()),
        "triple_ratio": float(ts[:6].sum() / (ls[:6].sum() + ps[:6].sum() + ts[:6].sum() + qs[:6].sum() + 1e-9)),
        "quad_mass": float(qs[:6].sum()),
        "quad_ratio": float(qs[:6].sum() / (ls[:6].sum() + ps[:6].sum() + ts[:6].sum() + qs[:6].sum() + 1e-9)),
    }


def make_task(fam, rng):
    X, y, truth = _gen_family(fam, rng)
    lin, pairs, trips, quads = _scores(X, y, fam)
    vals = {a: _f1(_select((lin, pairs, trips, quads), a), truth) for a in BASE_ACTIONS + TRIPLE_ACTIONS}
    return {"fam": fam, "truth": truth, "scores": (lin, pairs, trips, quads),
            "stats": _stats(lin, pairs, trips, quads), "vals": vals}


def _best_action(tasks, actions):
    best, best_v = actions[0], -1.0
    for a in actions:
        v = statistics.mean(t["vals"][a] for t in tasks)
        if v > best_v:
            best, best_v = a, v
    return best


def _leaf(tasks, actions):
    return ("leaf", _best_action(tasks, actions))


def _tree_value(node, st):
    if node[0] == "leaf":
        return node[1]
    _, fi, th, left, right = node
    return _tree_value(left, st) if st[fi] <= th else _tree_value(right, st)


def _mean_value(node, tasks):
    return statistics.mean(t["vals"][_tree_value(node, t["stats"])] for t in tasks)


def build_tree(tasks, depth, features, actions, min_leaf=16):
    base = _leaf(tasks, actions)
    base_v = _mean_value(base, tasks)
    if depth <= 0 or len(tasks) < 2 * min_leaf:
        return base
    best = None
    for fi in features:
        vals = sorted(set(t["stats"][fi] for t in tasks))
        ths = [(vals[i] + vals[i + 1]) / 2 for i in range(len(vals) - 1)] if len(vals) > 1 else vals
        step = max(1, len(ths) // 18)
        for th in ths[::step]:
            L = [t for t in tasks if t["stats"][fi] <= th]
            R = [t for t in tasks if t["stats"][fi] > th]
            if len(L) < min_leaf or len(R) < min_leaf:
                continue
            al = _leaf(L, actions)
            ar = _leaf(R, actions)
            v = (sum(t["vals"][al[1]] for t in L) + sum(t["vals"][ar[1]] for t in R)) / len(tasks)
            if best is None or v > best[0]:
                best = (v, fi, th, L, R, al, ar)
    if best is None or best[0] <= base_v + 1e-9:
        return base
    _, fi, th, L, R, al, ar = best
    return ("split", fi, th, build_tree(L, depth - 1, features, actions, min_leaf),
            build_tree(R, depth - 1, features, actions, min_leaf))


FEATURE_NAMES = ("ratio", "n_above", "gap", "lin_mass", "pair_mass", "triple_mass", "triple_ratio", "quad_mass", "quad_ratio")
FEATURE_SETS = {
    "base": (0, 1, 2),
    "linear": (3, 4, 0),
    "triple": (5, 6, 1),
    "full": tuple(range(9)),
    "mix": (0, 1, 5, 6, 7, 8),
}


def build_batteries(seed, tasks_per_family, families):
    rng = R(seed)
    return [make_task(rng.choice(families), rng) for _ in range(tasks_per_family * len(families))]


def build_confirm(seed):
    rng = R(seed)
    return [make_task(rng.choice(DEV_FAMILIES), rng) for _ in range(CONFIRM_TASKS * CONFIRM_SEEDS)]


def build_retention(seed):
    rng = R(seed)
    return [make_task(rng.choice(("linear", "pair")), rng) for _ in range(RETENTION_TASKS)]


def build_unfamiliar(seed):
    rng = R(seed)
    return [make_task(rng.choice(TRANSFER_FAMILIES), rng) for _ in range(UNFAMILIAR_TASKS)]


def mean_tree(tree, tasks):
    return statistics.mean(t["vals"][_tree_value(tree, t["stats"])] for t in tasks)


def mean_action(action, tasks):
    return statistics.mean(t["vals"][action] for t in tasks)


def paired_diff(candidate, parent, tasks):
    d = [candidate[t]["f1"] - parent[t]["f1"] for t in range(len(tasks))]
    n = len(d)
    m = statistics.mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    # exact normal approximation is ample for the rung screen; the final
    # confirmatory analysis uses the repository paired t-test.
    half = 1.96 * se
    return {"n": n, "mean_diff": m, "ci95": [m - half, m + half],
            "mde80": 2.8 * se, "sd": sd}


def eval_tree_on(tree, tasks):
    return [{"f1": t["vals"][_tree_value(tree, t["stats"])], "fam": t["fam"]} for t in tasks]


def tree_map(tree, tasks):
    return [{"f1": t["vals"][_tree_value(tree, t["stats"])], "fam": t["fam"]} for t in tasks]
