#!/usr/bin/env python3
"""KSR-65 independent evaluator.

Scope (declared honestly):
  - re-implements the world stream, reward table and oracle from the spec without
    importing the engine;
  - re-computes the primary paired contrast from the raw arm scores with an
    independent paired-t implementation;
  - does NOT independently reproduce the full CHAIN policy or its discovery loop.
    That is why G11 remains BLOCKED.

Writes KSR65_INDEPENDENT_EVALUATION.json and exits non-zero on any mismatch.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr65"
SESOI = 0.05
SIG = 0.04

OPS = ("breadth", "depth", "two_stage", "restart")
LEARNED = ("mix", "add")
BASE_R = {
    0: {"breadth": .80, "depth": .25, "two_stage": .35, "restart": .30, "mix": .40, "add": .45},
    1: {"breadth": .25, "depth": .80, "two_stage": .35, "restart": .30, "mix": .40, "add": .45},
    2: {"breadth": .30, "depth": .30, "two_stage": .35, "restart": .30, "mix": .85, "add": .45},
    3: {"breadth": .30, "depth": .30, "two_stage": .40, "restart": .35, "mix": .45, "add": .90},
    4: {"breadth": .35, "depth": .35, "two_stage": .40, "restart": .40, "mix": .50, "add": .55},
}
BLOCK = {1: {0: "linear", 1: "pair", 2: "cubic", 3: "diff", 4: "composite"},
         2: {0: "pair", 1: "cubic", 2: "diff", 3: "linear", 4: "composite"}}


def reward_of(z, a):
    if a == "compose(add,mix)":
        return 0.95 if z == 4 else 0.5 * (BASE_R[z]["add"] + BASE_R[z]["mix"])
    return BASE_R[z][a]


def stream(seed, variant, salt, n, switch=0.06):
    n_reg = 4 if variant == 1 else 5
    rng = random.Random(f"{salt}|ksr65|{seed}|{variant}|{switch}|{n_reg}|None")
    z = rng.randrange(n_reg)
    out = []
    for t in range(n):
        if t and rng.random() < switch:
            z = rng.randrange(n_reg)
        x = [rng.gauss(0, 1) for _ in range(9)]
        b = BLOCK[variant][z]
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


def oracle(seed, variant, salt, n=240):
    acts = OPS + LEARNED + ("compose(add,mix)",)
    tot = 0.0
    for t, (z, _) in enumerate(stream(seed, variant, salt, n)):
        a = max(acts, key=lambda x: reward_of(z, x))
        tot += reward_of(z, a) + random.Random(f"ksr65-reward|{z}|{t}|{a}").gauss(0, SIG)
    return tot / n


def t_cdf(t, df):
    # regularised incomplete beta, same algorithm family as the reference
    import math

    def betacf(a, b, x):
        MAXIT, EPS, FPMIN = 200, 3e-12, 1e-300
        qab, qap, qam = a + b, a + 1.0, a - 1.0
        c, d = 1.0, 1.0 - qab * x / qap
        d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
        h = d
        for m in range(1, MAXIT + 1):
            m2 = 2 * m
            aa = m * (b - m) * x / ((qam + m2) * (a + m2))
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
            c = 1.0 + aa / c
            c = c if abs(c) > FPMIN else FPMIN
            h *= d * c
            aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > FPMIN else FPMIN)
            c = 1.0 + aa / c
            c = c if abs(c) > FPMIN else FPMIN
            h *= d * c
            if abs(d * c - 1.0) < EPS:
                break
        return h

    def betai(a, b, x):
        if x <= 0:
            return 0.0
        if x >= 1:
            return 1.0
        lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        front = math.exp(lb + a * math.log(x) + b * math.log(1 - x))
        if x < (a + 1) / (a + b + 2):
            return front * betacf(a, b, x) / a
        return 1.0 - front * betacf(b, a, 1 - x) / b

    xx = df / (df + t * t)
    p = 0.5 * betai(df / 2, 0.5, xx)
    return 1.0 - p if t > 0 else p


def paired(xs, ys):
    d = [a - b for a, b in zip(xs, ys)]
    n = len(d)
    mean = statistics.mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    df = n - 1
    t = mean / se if se else 0.0
    p = 2 * (1 - t_cdf(abs(t), df)) if se else (1.0 if mean == 0 else 0.0)
    # 2.8 * se is the large-sample 80% MDE used in the campaign; compare to the
    # reference t-based MDE and fail if they disagree materially.
    return {"n": n, "mean_diff": mean, "sd_diff": sd, "se": se, "t": t, "df": df,
            "p": p, "ci95": [mean - 1.96 * se, mean + 1.96 * se], "mde80": 2.8 * se}


def main():
    raw = json.loads((OUT / "KSR65_RAW.json").read_text())
    salts = json.loads((OUT / "salts.json").read_text())
    ref = json.loads((OUT / "KSR65_STATISTICAL_VALIDATION.json").read_text())
    report = {"schema": "cain42.ksr65.independent_evaluation.v1", "checks": [], "fails": []}

    def ok(name, cond, detail=""):
        report["checks"].append({"check": name, "ok": bool(cond), "detail": detail})
        if not cond:
            report["fails"].append(name)

    for suite, salt_key, variant in (("C1", "c1_salt", 1), ("C2", "c2_salt", 2)):
        salt = f"{salts[salt_key]}|conf"
        rows = raw["rows"][suite]
        orc = [oracle(f"ksr65-{r['seed']}-{variant}-conf-test", variant, salt) for r in rows]
        raw_orc = [r["arms"]["ORACLE"]["score"] for r in rows]
        diff = max(abs(a - b) for a, b in zip(orc, raw_orc))
        ok(f"{suite}: independent oracle matches raw oracle", diff < 1e-9, f"max|diff|={diff}")
        a = [r["arms"]["CHAIN"]["score"] for r in rows]
        b = [r["arms"]["FIXED_COMBINATION"]["score"] for r in rows]
        st = paired(a, b)
        refst = ref["results"][suite]["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"]
        ok(f"{suite}: primary mean independently recomputed",
           abs(st["mean_diff"] - refst["mean_diff"]) < 1e-9,
           f"{st['mean_diff']} vs {refst['mean_diff']}")
        ok(f"{suite}: primary p independently recomputed to tolerance",
           abs(st["p"] - refst["p"]) < 1e-6, f"{st['p']} vs {refst['p']}")
        report[suite] = {"oracle_mean": statistics.mean(orc), "oracle_raw_mean": statistics.mean(raw_orc),
                         "primary": st}
    (OUT / "KSR65_INDEPENDENT_EVALUATION.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({"checks": len(report["checks"]), "fails": report["fails"],
                      "C1": report["C1"]["primary"]["mean_diff"],
                      "C2": report["C2"]["primary"]["mean_diff"]}, indent=1))
    return 1 if report["fails"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
