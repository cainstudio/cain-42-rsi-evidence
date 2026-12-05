#!/usr/bin/env python3
"""KSR-65 offline verifier. Standard library only. No network.

Recomputes the arm means and the primary paired contrast from the raw arm scores,
checks the prereg/salt commitments, the factorial and per-rung structure, the
gates, the independent evaluation, and the manifest + Merkle root.
Exits 0 only if every check passes.
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SESOI = 0.05
ARMS = ["CHAIN", "RESET", "NO_META", "RANDOM_COMMITTED", "INHERIT_ONLY",
        "FIXED_COMBINATION", "FIXED_ADAPTATION", "FIXED_SYNTHESIS",
        "FIXED_REPRESENTATION", "ADAPTIVE_ONLY", "SYNTHESIS_ONLY",
        "REPRESENTATION_ONLY", "ORACLE"]
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAILS = []
CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)
    else:
        print("ok:", msg)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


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


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * betai(df / 2, 0.5, x)
    return 1.0 - p if t > 0 else p


def t_ppf(q, df):
    lo, hi = -1e4, 1e4
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def paired(xs, ys):
    d = [a - b for a, b in zip(xs, ys)]
    n = len(d)
    mean = statistics.mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    df = n - 1
    if se and df:
        t = mean / se
        p = 2 * (1 - t_cdf(abs(t), df))
        half = t_ppf(0.975, df) * se
    else:
        t, p, half = 0.0, (1.0 if mean == 0 else 0.0), 0.0
    mde = (t_ppf(0.975, df) + t_ppf(0.80, df)) * se if df else float("inf")
    return {"n": n, "mean_diff": mean, "sd_diff": sd, "se": se, "t": t, "df": df,
            "p": p, "ci95": [mean - half, mean + half], "mde80": mde}


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def merkle(leaves):
    level = list(leaves)
    tree = [level]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            nxt.append(level[i] if i + 1 == len(level)
                       else hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest())
        tree.append(nxt)
        level = nxt
    return tree


def main():
    print("KSR-65 offline verification")
    print("=" * 60)
    required = ["KSR65_PREREGISTRATION.json", "PREREG_SHA256.txt", "SALTS_COMMITMENT.json",
                "salts.json", "KSR65_RAW.json", "KSR65_STATISTICAL_VALIDATION.json",
                "KSR65_FACTORIAL_ABLATIONS.json", "KSR65_PER_RUNG_CONTRIBUTIONS.json",
                "KSR65_BREAKTHROUGH_GATES.json", "KSR65_INDEPENDENT_EVALUATION.json",
                "manifest.json", "merkle_root.txt", "merkle_tree.json"]
    for n in required:
        check((HERE / n).exists(), f"present: {n}")
    if FAILS:
        return finish()

    prereg_sha = sha(HERE / "KSR65_PREREGISTRATION.json")
    recorded = (HERE / "PREREG_SHA256.txt").read_text().strip()
    salts = json.loads((HERE / "salts.json").read_text())
    commit = json.loads((HERE / "SALTS_COMMITMENT.json").read_text())
    check(prereg_sha == recorded, "prereg SHA-256 matches PREREG_SHA256.txt")
    check(prereg_sha == commit["prereg_sha256"], "commitment binds the prereg SHA-256")
    canon = hashlib.sha256(json.dumps(salts, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    check(canon == commit["commitment_sha256_of_canonical_salts_json"],
          "revealed salts hash to the pre-run commitment")

    raw = json.loads((HERE / "KSR65_RAW.json").read_text())
    check(raw.get("pilot") is False, "raw file is the final, not the pilot")
    check(len(raw["seeds"]) == 24, "24 development seeds")
    for suite in ("C1", "C2"):
        rows = raw["rows"][suite]
        check(len(rows) == 24, f"{suite}: 24 seed rows")
        for r in rows:
            check(all(a in r["arms"] for a in ARMS), f"{suite} seed {r['seed']}: all arms present")
            if FAILS:
                break
        check(all(len(r["per_gen_scores"]) == 5 for r in rows), f"{suite}: 5 per-generation scores")
        check(all(len(r["chain_hist"]) == 5 for r in rows), f"{suite}: 5 lineage records")

    stats = json.loads((HERE / "KSR65_STATISTICAL_VALIDATION.json").read_text())
    for suite in ("C1", "C2"):
        rows = raw["rows"][suite]
        for arm in ARMS:
            got = statistics.mean(r["arms"][arm]["score"] for r in rows)
            check(close(got, stats["results"][suite]["arm_means"][arm], 1e-9),
                  f"{suite} {arm}: arm mean recomputed")
        for arm, ctrl in (("CHAIN", "FIXED_COMBINATION"), ("CHAIN", "RESET"),
                          ("CHAIN", "NO_META"), ("CHAIN", "INHERIT_ONLY")):
            st = paired([r["arms"][arm]["score"] for r in rows],
                        [r["arms"][ctrl]["score"] for r in rows])
            got = stats["results"][suite]["contrasts"][f"{arm}_MINUS_{ctrl}"]
            check(close(st["mean_diff"], got["mean_diff"], 1e-9),
                  f"{suite} {arm}-{ctrl}: mean recomputed")
            check(close(st["p"], got["p"], 1e-8), f"{suite} {arm}-{ctrl}: p recomputed")
            check(all(close(a, b, 1e-9) for a, b in zip(st["ci95"], got["ci95"])),
                  f"{suite} {arm}-{ctrl}: CI recomputed")
            check(close(st["mde80"], got["mde80"], 1e-9), f"{suite} {arm}-{ctrl}: MDE80 recomputed")

    fac = json.loads((HERE / "KSR65_FACTORIAL_ABLATIONS.json").read_text())
    for suite in ("C1", "C2"):
        check(len(fac[suite]["cells"]) == 8, f"{suite}: 8 factorial cells")
        for k in ("AB", "AC", "BC", "ABC"):
            check(k in fac[suite]["interactions"], f"{suite}: interaction {k} present")
        for k in ("A", "B", "C"):
            check(k in fac[suite]["main_effects"], f"{suite}: main effect {k} present")

    pr = json.loads((HERE / "KSR65_PER_RUNG_CONTRIBUTIONS.json").read_text())
    for suite in ("C1", "C2"):
        check(list(pr[suite]["contributions"]) == [f"G{i}" for i in range(1, 6)],
              f"{suite}: per-rung G1..G5 present")
        check("contribution_slope" in pr[suite], f"{suite}: contribution slope present")

    gates = json.loads((HERE / "KSR65_BREAKTHROUGH_GATES.json").read_text())
    allowed = {"PASS", "PARTIAL", "FAIL", "NULL", "BLOCKED", "UNDERPOWERED", "NEGATIVE", "INFORMATIVE_NULL"}
    for i in range(12):
        g = gates[f"G{i}"]
        check(g["status"] in allowed, f"G{i}: status is a declared category ({g['status']})")
    check(gates["G11"]["status"] == "BLOCKED", "G11 independent reproduction is BLOCKED")
    check(gates["status_line"] == STATUS_LINE, "status line is the exact required line")
    for k in ("AGI", "established RSI", "Level E", "external reproduction"):
        check(k in gates["not_claimed"], f"not claimed: {k}")

    ind = json.loads((HERE / "KSR65_INDEPENDENT_EVALUATION.json").read_text())
    check(ind["fails"] == [], "independent evaluator reports no failures")
    for suite in ("C1", "C2"):
        check(close(ind[suite]["oracle_mean"], ind[suite]["oracle_raw_mean"], 1e-9),
              f"{suite}: independent oracle matches raw oracle")

    manifest = json.loads((HERE / "manifest.json").read_text())
    check(manifest["prereg_sha256"] == prereg_sha, "manifest binds the prereg hash")
    for name, rec in manifest["files"].items():
        p = HERE / name
        if not p.exists():
            p = ROOT / name
        check(p.exists(), f"manifest file exists: {name}")
        if p.exists():
            check(sha(p) == rec["sha256"], f"manifest hash: {name}")
            check(p.stat().st_size == rec["bytes"], f"manifest size: {name}")
    leaves = sorted([v["sha256"] for v in manifest["files"].values()] + [sha(HERE / "manifest.json")])
    root = merkle(leaves)[-1][0]
    check((HERE / "merkle_root.txt").read_text().strip() == root, "merkle root recomputed")
    tree = json.loads((HERE / "merkle_tree.json").read_text())
    check(tree["root"] == root, "merkle_tree.json root matches")
    check(len(tree["levels"][0]) == len(leaves), "merkle leaf count matches")

    return finish()


def finish():
    print("=" * 60)
    if FAILS:
        print(f"VERIFICATION FAILED: {len(FAILS)} failure(s) out of {CHECKS} checks")
        return 1
    print(f"VERIFICATION PASSED: {CHECKS} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
