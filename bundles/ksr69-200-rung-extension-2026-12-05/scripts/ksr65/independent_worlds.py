"""Independently implemented confirmatory task generator (KSR-65).

This file deliberately does not import the development generators in
``cain.ksr65.core``.  It re-implements the seven families with:

  * a different RNG (Python ``random.Random`` seeded by SHA-256, not numpy PCG64)
  * a different dimension (d = 9 rather than 8)
  * a different feature scale and label-noise rate
  * a different boolean formula set
  * a different regime-segmentation procedure

Only the data containers (Task/Mission) and the fixed split indices are shared,
so that the same evaluator can consume both generators.  The confirmatory salts
are revealed only after the preregistration commitment is fixed.
"""
from __future__ import annotations

import hashlib
import random

import numpy as np

from cain.ksr65.core import Mission, Task

D_INDEPENDENT = 9
N_INDEPENDENT = 170
TR = (0, 90)
VA = (90, 140)
TE = (140, 170)

FAMILIES = ("linear", "pair", "triple", "bool", "mixed", "regime", "novel")
BASE = ("linear", "pair", "triple", "bool", "mixed")


def _rng(salt: str) -> random.Random:
    h = hashlib.sha256(("INDEPENDENT|" + salt).encode("utf-8")).hexdigest()
    return random.Random(int(h[:16], 16))


def _pairs(d):
    return [(i, j) for i in range(d) for j in range(i + 1, d)]


def _triples(d):
    return [
        (i, j, k)
        for i in range(d)
        for j in range(i + 1, d)
        for k in range(j + 1, d)
    ]


# A different formula set from the development generator.
FORMULAS = (
    lambda a, b, c, d: (a ^ b) ^ (c & d),
    lambda a, b, c, d: (a & c) | (b ^ d),
    lambda a, b, c, d: (a | c) & (b ^ d),
    lambda a, b, c, d: (a & b) | (c ^ d),
    lambda a, b, c, d: (a ^ c) & (b | d),
)

NOVEL_FORMULAS = (
    lambda a, b, c, d: (a ^ b) ^ (c & d),
    lambda a, b, c, d: (a & c) | (b ^ d),
    lambda a, b, c, d: (a | c) & (b ^ d),
)


def make_task(salt: str, family: str, d: int = D_INDEPENDENT, n: int = N_INDEPENDENT) -> Task:
    rng = _rng(f"{salt}|{family}")
    X = np.asarray([[rng.gauss(0.0, 1.12) for _ in range(d)] for _ in range(n)], dtype=float)
    bits = X > 0.0
    pairs = _pairs(d)
    triples = _triples(d)

    if family == "linear":
        idx = rng.sample(range(d), 4)
        w = {int(i): rng.gauss(0.0, 1.0) for i in idx}
        score = X @ np.asarray([w.get(i, 0.0) for i in range(d)])
    elif family == "pair":
        sel = rng.sample(pairs, 3)
        score = np.zeros(n)
        for i, j in sel:
            score += rng.gauss(0.0, 1.0) * X[:, i] * X[:, j]
    elif family == "triple":
        i, j, k = rng.sample(range(d), 3)
        l, m = rng.sample(range(d), 2)
        score = 1.5 * X[:, i] * X[:, j] * X[:, k] + 0.30 * X[:, l] * X[:, m]
    elif family == "bool":
        idx = rng.sample(range(d), 4)
        a, b, c, e = (bits[:, int(v)] for v in idx)
        score = np.where(FORMULAS[rng.randrange(len(FORMULAS))](a, b, c, e), 1.0, -1.0)
    elif family == "mixed":
        idx = rng.sample(range(d), 4)
        a, b = bits[:, idx[0]], bits[:, idx[1]]
        tsel = rng.sample(triples, 2)
        c = (X[:, tsel[0][0]] * X[:, tsel[0][1]] * X[:, tsel[0][2]]) > 0.0
        e = (X[:, tsel[1][0]] * X[:, tsel[1][1]] * X[:, tsel[1][2]]) > 0.0
        score = np.where(FORMULAS[rng.randrange(len(FORMULAS))](a, b, c, e), 1.0, -1.0)
    elif family == "novel":
        tsel = rng.sample(triples, 4)
        lits = []
        for i, j, k in tsel:
            lits.append((X[:, i] * X[:, j] * X[:, k]) > 0.0)
        score = np.where(NOVEL_FORMULAS[rng.randrange(len(NOVEL_FORMULAS))](*lits), 1.0, -1.0)
    else:
        raise ValueError(family)

    y = np.where(score >= 0.0, 1, -1).astype(np.int8)
    bad = np.asarray([rng.random() < 0.07 for _ in range(n)])
    y[bad] *= -1
    if (y > 0).sum() < 5 or (y < 0).sum() < 5:
        return make_task(salt + "|retry", family, d=d, n=n)
    return Task(tid=f"{salt}|{family}", family=family, X=X, y=y)


def make_mission(salt, family, stream_len=6, d=D_INDEPENDENT, n=N_INDEPENDENT) -> Mission:
    if family == "regime":
        rng = _rng(f"{salt}|regime")
        nseg = 2 if rng.random() < 0.5 else 3
        segs = rng.sample(BASE, nseg)
        lengths = [stream_len // nseg] * nseg
        for k in range(stream_len - sum(lengths)):
            lengths[k] += 1
        subs = []
        for k, seg in enumerate(segs):
            subs += [seg] * lengths[k]
        rng.shuffle(subs)
        tasks = []
        for t, sub in enumerate(subs):
            task = make_task(f"{salt}|regime|{t}", sub, d=d, n=n)
            task.tid = f"{salt}|regime|{t}"
            task.family = sub
            task.stream = salt
            task.pos = t
            tasks.append(task)
        return Mission(mid=salt, family="regime", tasks=tasks)

    tasks = []
    for t in range(stream_len):
        task = make_task(f"{salt}|{family}|{t}", family, d=d, n=n)
        task.tid = f"{salt}|{family}|{t}"
        task.stream = salt
        task.pos = t
        tasks.append(task)
    return Mission(mid=salt, family=family, tasks=tasks)


def make_dataset(salt, families=FAMILIES, missions_per_family=12, stream_len=6, d=D_INDEPENDENT):
    out = []
    for fam in families:
        for m in range(missions_per_family):
            out.append(make_mission(f"{salt}|{fam}|m{m}", fam, stream_len=stream_len, d=d))
    return out
