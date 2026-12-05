#!/usr/bin/env python3
"""Offline verifier for KSR-51 curriculum-free search.

Standard library only. No network. Recomputes, from the frozen prereg, the
revealed salts and the raw JSONL:

  1. prereg SHA-256 and salt commitment;
  2. every dev candidate evaluation and every held-out vector;
  3. the paired statistics and the gates, independently of the published files;
  4. the manifest hashes and the Merkle root.

Exits 0 only if every check passes.

    python3 artifacts/ksr51_curriculum_free/verify_offline.py
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPS = ("breadth", "depth", "two_stage", "restart", "ensemble", "allocation")
OP = {
    "A": {"breadth": 0.75, "depth": 0.05, "two_stage": 0.30, "restart": 0.20, "ensemble": 0.20, "allocation": 0.20},
    "B": {"breadth": 0.05, "depth": 0.85, "two_stage": 0.30, "restart": 0.20, "ensemble": 0.20, "allocation": 0.20},
    "C": {"breadth": 0.30, "depth": 0.30, "two_stage": 0.65, "restart": 0.20, "ensemble": 0.20, "allocation": 0.20},
    "D": {"breadth": 0.15, "depth": 0.15, "two_stage": 0.20, "restart": 0.80, "ensemble": 0.20, "allocation": 0.20},
    "E": {"breadth": 0.30, "depth": 0.30, "two_stage": 0.30, "restart": 0.30, "ensemble": 0.30, "allocation": 0.30},
}
BEST_BASE = {"A": "breadth", "B": "depth", "C": "two_stage", "D": "restart", "E": "breadth"}
NOISE = 0.010
DEV = 60
HELD = 50
BUDGET = 48
SEEDS = 24
SESOI = 0.05
ALPHA = 0.05
POWER = 0.80
ARMS = ("GENERIC", "NO_NOVELTY", "FIXED_MIX", "RANDOM_MIX")
STATUS_LINE = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"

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


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---- program algebra (independent copy) ------------------------------------
def base(op):
    return ("base", op)


def from_json(x):
    if x[0] == "base":
        return ("base", x[1])
    if x[0] == "mix":
        return ("mix", from_json(x[1]), from_json(x[2]), x[3])
    return ("max", from_json(x[1]), from_json(x[2]))


def to_json(a):
    if a[0] == "base":
        return ["base", a[1]]
    if a[0] == "mix":
        return ["mix", to_json(a[1]), to_json(a[2]), a[3]]
    return ["max", to_json(a[1]), to_json(a[2])]


def pstr(a):
    return json.dumps(to_json(a), separators=(",", ":"))


def numeric(kind, a):
    if a[0] == "base":
        return OP[kind][a[1]]
    if a[0] == "mix":
        return a[3] * numeric(kind, a[1]) + (1.0 - a[3]) * numeric(kind, a[2])
    return max(numeric(kind, a[1]), numeric(kind, a[2]))


def is_bd_mix(a):
    if a[0] != "mix" or abs(a[3] - 0.5) > 1e-12:
        return False
    return {pstr(a[1]), pstr(a[2])} == {pstr(base("breadth")), pstr(base("depth"))}


def is_target(a):
    if a[0] != "max":
        return False
    kids = (a[1], a[2])
    return any(is_bd_mix(k) for k in kids) and any(k == base("two_stage") for k in kids)


def contains_intermediate(a):
    if is_bd_mix(a):
        return True
    if a[0] == "base":
        return False
    return contains_intermediate(a[1]) or contains_intermediate(a[2])


def score(kind, a):
    if kind != "E":
        return numeric(kind, a)
    if is_target(a):
        return 0.90
    if a[0] == "max" and any(is_bd_mix(k) for k in (a[1], a[2])):
        return 0.65
    if a[0] == "max" and all(k[0] == "base" for k in (a[1], a[2])):
        return 0.55
    if is_bd_mix(a):
        return 0.45
    return numeric(kind, a)


def reward(kind, mid, a):
    r = random.Random(f"{kind}|{mid}|{pstr(a)}")
    return score(kind, a) + r.gauss(0.0, NOISE)


# ---- paired t (independent copy of cain.decidability.stats) -----------------
def _betacf(a, b, x):
    MAXIT, EPS, FPMIN = 200, 3.0e-12, 1.0e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, MAXIT + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def _betai(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * _betai(df / 2.0, 0.5, x)
    return 1.0 - p if t > 0 else p


def t_ppf(q, df):
    lo, hi = -1.0e4, 1.0e4
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def paired(xs, ys):
    n = len(xs)
    diffs = [float(a) - float(b) for a, b in zip(xs, ys)]
    mean = sum(diffs) / n
    var = sum((d - mean) ** 2 for d in diffs) / (n - 1) if n > 1 else 0.0
    sd = math.sqrt(var)
    se = sd / math.sqrt(n) if n else 0.0
    df = n - 1
    if se > 0 and df > 0:
        t = mean / se
        p = 2.0 * (1.0 - t_cdf(abs(t), df))
        half = t_ppf(0.975, df) * se
    else:
        t = 0.0
        p = 1.0 if mean == 0 else 0.0
        half = 0.0
    mde = (t_ppf(0.975, df) + t_ppf(POWER, df)) * se if df > 0 else float("inf")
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
            if i + 1 == len(level):
                nxt.append(level[i])
            else:
                nxt.append(hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest())
        tree.append(nxt)
        level = nxt
    return tree


def main():
    print("KSR-51 curriculum-free offline verification")
    print("=" * 60)
    prereg_p = HERE / "KSR51_CURRICULUM_FREE_PREREG.json"
    canonical_p = HERE / "KSR51_CURRICULUM_FREE_PREREG_CANONICAL.json"
    prereg_manifest_p = HERE / "PREREG_MANIFEST.json"
    salts_p = HERE / "salts.json"
    commit_p = HERE / "SALTS_COMMITMENT.json"
    for p in (prereg_p, canonical_p, prereg_manifest_p, salts_p, commit_p):
        check(p.exists(), f"present: {p.name}")
    if FAILS:
        return finish()

    prereg_sha = sha_file(prereg_p)
    canonical_sha = sha_file(canonical_p)
    recorded = (HERE / "PREREG_SHA256.txt").read_text()
    salts = json.loads(salts_p.read_text())
    commitment = json.loads(commit_p.read_text())
    pm = json.loads(prereg_manifest_p.read_text())
    check(prereg_sha in recorded, "operationalization SHA-256 is recorded")
    check(canonical_sha in recorded, "canonical prereg SHA-256 is recorded")
    check(canonical_sha == "62331be9939df9f24e9eb5aa50b8480d1691d80006a2b8dc5dded01e825be8f8",
          "canonical prereg SHA-256 is the committed upstream hash")
    check(canonical_sha == pm["canonical_prereg"]["sha256"], "prereg manifest binds the canonical hash")
    check(prereg_sha == pm["operationalization"]["sha256"], "prereg manifest binds the operationalization hash")
    check(prereg_sha == salts["prereg_sha256"], "salts bind the operationalization SHA-256")
    check(prereg_sha == commitment["prereg_sha256"], "commitment binds the operationalization SHA-256")
    canon = hashlib.sha256(json.dumps(salts, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    check(canon == commitment["commitment_sha256_of_canonical_salts_json"],
          "revealed salts hash to the pre-run commitment")
    sealed_sha = hashlib.sha256(salts["sealed_eval_salt"].encode()).hexdigest()
    check(sealed_sha == commitment["sealed_eval_salt_commitment_sha256"],
          "sealed eval salt matches its commitment")
    check(len(salts["search_salts"]) == SEEDS, "24 search salts")
    check(len(set(salts["search_salts"])) == SEEDS, "search salts are distinct")

    evals = [json.loads(l) for l in (HERE / "raw_evaluations.jsonl").read_text().splitlines() if l.strip()]
    seeds = [json.loads(l) for l in (HERE / "raw_seed_summary.jsonl").read_text().splitlines() if l.strip()]
    check(len(seeds) == SEEDS, "24 seed summaries")
    check(len(evals) == SEEDS * len(ARMS) * BUDGET,
          f"raw evaluation count == 24*4*48 ({len(evals)})")

    dev_salt = salts["search_salts"]
    sealed = salts["sealed_eval_salt"]

    # Recompute every dev evaluation.
    dev_recomputed = 0
    for e in evals:
        si, arm = e["seed_index"], e["arm"]
        a = from_json(e["program"])
        vals = [reward("E", f"{dev_salt[si]}:{i}", a) for i in range(DEV)]
        mean = statistics.mean(vals)
        succ = sum(1 for v in vals if v >= 0.50)
        if not close(mean, e["dev_mean"], 1e-12) or succ != e["dev_successes"]:
            FAILS.append(f"dev mismatch seed {si} {arm} step {e['step']}")
        dev_recomputed += 1
    check(dev_recomputed == len(evals), "all dev evaluations recomputed")

    # Per arm/seed: exactly 48, unique candidates, selected flag on the best dev mean.
    by = {}
    for e in evals:
        by.setdefault((e["seed_index"], e["arm"]), []).append(e)
    for si in range(SEEDS):
        for arm in ARMS:
            rows = by.get((si, arm), [])
            check(len(rows) == BUDGET, f"seed {si} {arm}: 48 evaluations")
            check(len({r["key"] for r in rows}) == BUDGET, f"seed {si} {arm}: distinct candidates")
            best = None
            for r in sorted(rows, key=lambda r: r["key"]):
                if best is None or r["dev_mean"] > best["dev_mean"]:
                    best = r
            sel = [r for r in rows if r["selected"]]
            check(len(sel) == 1 and sel[0]["key"] == best["key"],
                  f"seed {si} {arm}: selected == max dev_mean")

    # Recompute held-out vectors and summaries.
    for s in seeds:
        si = s["seed_index"]
        check(s["dev_salt"] == dev_salt[si], f"seed {si}: summarized dev salt matches")
        for arm in ARMS:
            a = s["arms"][arm]
            prog = from_json(a["selected"])
            hv = []
            for kind in ("A", "B", "C", "D"):
                b = base(BEST_BASE[kind])
                for i in range(HELD):
                    hv.append(reward(kind, f"{sealed}:{si}:{kind}:{i}", b))
            for i in range(HELD):
                hv.append(reward("E", f"{sealed}:{si}:E:{i}", prog))
            check(len(hv) == len(a["held_vector"]), f"seed {si} {arm}: held vector length")
            check(all(close(x, y, 1e-12) for x, y in zip(hv, a["held_vector"])),
                  f"seed {si} {arm}: held vector recomputed")
            check(close(statistics.mean(hv), a["held_mean"], 1e-12),
                  f"seed {si} {arm}: held mean recomputed")
            check(a["selected_key"] == pstr(prog), f"seed {si} {arm}: selected key matches")
            check(bool(a["selected_has_intermediate"]) == contains_intermediate(prog),
                  f"seed {si} {arm}: intermediate flag")
            check(bool(a["target_hit"]) == is_target(prog), f"seed {si} {arm}: target flag")

    # Recompute paired stats and gates.
    stats = json.loads((HERE / "paired_stats.json").read_text())
    gates = json.loads((HERE / "gates.json").read_text())
    vec = {arm: [s["arms"][arm]["held_mean"] for s in seeds] for arm in ARMS}
    for name, treat, ctrl in (
        ("GENERIC_MINUS_NO_NOVELTY", "GENERIC", "NO_NOVELTY"),
        ("GENERIC_MINUS_FIXED_MIX", "GENERIC", "FIXED_MIX"),
        ("GENERIC_MINUS_RANDOM_MIX", "GENERIC", "RANDOM_MIX"),
        ("NO_NOVELTY_MINUS_FIXED_MIX", "NO_NOVELTY", "FIXED_MIX"),
    ):
        rec = paired(vec[treat], vec[ctrl])
        got = stats["contrasts"][name]
        for k in ("n", "mean_diff", "sd_diff", "se", "t", "p", "mde80"):
            check(close(rec[k], got[k], 1e-9), f"{name}: {k} recomputed")
        check(all(close(x, y, 1e-9) for x, y in zip(rec["ci95"], got["ci95"])),
              f"{name}: CI recomputed")
    prim = stats["contrasts"]["GENERIC_MINUS_NO_NOVELTY"]
    mde_gate = prim["mde80"] <= SESOI
    pass_gate = prim["mean_diff"] >= SESOI and prim["ci95"][0] > 0.0 and mde_gate
    neg_gate = prim["mean_diff"] <= -SESOI and prim["ci95"][1] < 0.0 and mde_gate
    verdict = "PASS" if pass_gate else ("NEGATIVE" if neg_gate else "NULL")
    check(gates["primary"]["mde80_gate_pass"] == mde_gate, "gate: MDE80 gate recomputed")
    check(gates["primary"]["verdict"] == verdict, f"gate: verdict recomputed ({verdict})")

    # Canonical prereg decision: must beat both no-novelty and fixed mix.
    fixed_rec = paired(vec["GENERIC"], vec["FIXED_MIX"])
    f_mde = fixed_rec["mde80"] <= SESOI
    f_pass = fixed_rec["mean_diff"] >= SESOI and fixed_rec["ci95"][0] > 0.0 and f_mde
    canonical = "PASS" if (pass_gate and f_pass) else "NULL"
    check(gates["canonical"]["verdict"] == canonical,
          f"canonical prereg verdict recomputed ({canonical})")
    check(close(gates["canonical"]["generic_minus_fixed_mix"]["mean_diff"],
                fixed_rec["mean_diff"], 1e-9),
          "canonical: generic - fixed recomputed")

    check(gates["status_line"] == STATUS_LINE, "status line is the exact required line")
    check(gates["external_reproduction"] == "NONE", "no external reproduction claimed")
    check(gates["model_calls"] == 0, "no model calls")
    for k in ("AGI", "established RSI", "Level E"):
        check(k in gates["not_claimed"], f"not claimed: {k}")
    check(gates["canonical_prereg_sha256"] == canonical_sha,
          "gates bind the canonical prereg hash")
    result = json.loads((HERE / "KSR51_RESULT.json").read_text())
    check(result["verdict"] == verdict, "result verdict matches recomputed gate")
    check(result["verdict_canonical_prereg"] == canonical,
          "result canonical verdict matches recomputed gate")
    check(result["prereg"]["canonical_sha256"] == canonical_sha,
          "result binds the canonical prereg hash")
    check(result["new_primitive_subclaim"].startswith("NOT TESTED"),
          "new-primitive subclaim not overclaimed")
    for k in ("AGI", "established RSI", "Level E", "external reproduction"):
        check(k in result["not_claimed"], f"result not claimed: {k}")

    # Recovery counts.
    for arm in ARMS:
        check(gates["recovery"][arm]["intermediate_in_selected"] ==
              sum(1 for s in seeds if s["arms"][arm]["selected_has_intermediate"]),
              f"recovery {arm}: intermediate_in_selected")
        check(gates["recovery"][arm]["intermediate_evaluated"] ==
              sum(1 for s in seeds if s["arms"][arm]["archive_has_intermediate"]),
              f"recovery {arm}: intermediate_evaluated")
        check(gates["recovery"][arm]["target_hit"] ==
              sum(1 for s in seeds if s["arms"][arm]["target_hit"]),
              f"recovery {arm}: target_hit")

    # Manifest + Merkle.
    manifest = json.loads((HERE / "manifest.json").read_text())
    root = HERE.parents[1]
    check(manifest["canonical_prereg_sha256"] == canonical_sha,
          "manifest binds the canonical prereg hash")
    for name, rec in manifest["files"].items():
        p = HERE / name
        if not p.exists():
            p = root / name
        check(p.exists(), f"manifest file exists: {name}")
        if p.exists():
            check(sha_file(p) == rec["sha256"], f"manifest hash: {name}")
            check(p.stat().st_size == rec["bytes"], f"manifest size: {name}")
    leaves = sorted([rec["sha256"] for rec in manifest["files"].values()] + [sha_file(HERE / "manifest.json")])
    root = merkle(leaves)[-1][0]
    check((HERE / "merkle_root.txt").read_text().strip() == root, "merkle root recomputed")
    tree = json.loads((HERE / "merkle_tree.json").read_text())
    check(tree["root"] == root, "merkle_tree.json root matches")
    check(len(tree["levels"][0]) == len(leaves), "merkle leaf count matches")

    # Raw count sanity: exactly 48 selected rows total per arm.
    for arm in ARMS:
        check(sum(1 for e in evals if e["arm"] == arm and e["selected"]) == SEEDS,
              f"{arm}: exactly one selected row per seed")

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
