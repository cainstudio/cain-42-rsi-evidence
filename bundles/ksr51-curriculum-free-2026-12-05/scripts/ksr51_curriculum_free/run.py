#!/usr/bin/env python3
"""KSR-51 curriculum-free search.

Tests whether a generic novelty / diversity / expected-information-gain search
recovers the intermediate action mix mix(breadth, depth, 0.5) without a preserve
curriculum, against three matched controls.

Design is frozen in:
    artifacts/ksr51_curriculum_free/KSR51_CURRICULUM_FREE_PREREG.json

One run only. No optional stopping. No exclusions. 24 seeds. 48 dev candidate
evaluations per arm per seed. The sealed evaluation salt is passed only to the
held-out scorer and is never visible to any search or selection function.

    python3 scripts/ksr51_curriculum_free/run.py
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cain.decidability.stats import paired  # noqa: E402

OUT = ROOT / "artifacts" / "ksr51_curriculum_free"
PREREG = OUT / "KSR51_CURRICULUM_FREE_PREREG.json"
SALTS_FILE = OUT / "salts.json"
COMMITMENT = OUT / "SALTS_COMMITMENT.json"

# ---- frozen world (identical to KSR-57/58) ---------------------------------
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
LAMBDA_NOVELTY = 0.25
LAMBDA_EIG = 0.25
SUCCESS = 0.50
SESOI = 0.05
ARMS = ("GENERIC", "NO_NOVELTY", "FIXED_MIX", "RANDOM_MIX")
MIX_BD = ("mix", ("base", "breadth"), ("base", "depth"), 0.5)
TARGET = ("max", ("base", "two_stage"), MIX_BD)  # canonical form


# ---- program algebra --------------------------------------------------------
def base(op: str):
    return ("base", op)


def bases():
    return [base(op) for op in OPS]


def pstr(a) -> str:
    """Stable structural key and reward-seed string."""
    if a[0] == "base":
        return json.dumps(["base", a[1]], separators=(",", ":"))
    if a[0] == "mix":
        return json.dumps(["mix", to_json(a[1]), to_json(a[2]), a[3]], separators=(",", ":"))
    return json.dumps(["max", to_json(a[1]), to_json(a[2])], separators=(",", ":"))


def to_json(a):
    if a[0] == "base":
        return ["base", a[1]]
    if a[0] == "mix":
        return ["mix", to_json(a[1]), to_json(a[2]), a[3]]
    return ["max", to_json(a[1]), to_json(a[2])]


def canon_op(op: str, a, b, w: float = 0.5):
    if pstr(a) > pstr(b):
        a, b = b, a
    if op == "mix":
        return ("mix", a, b, w)
    return ("max", a, b)


def depth(a) -> int:
    if a[0] == "base":
        return 0
    return 1 + max(depth(a[1]), depth(a[2]))


def children(a):
    if depth(a) >= 2:
        return []
    found = {}
    for b in bases():
        for op in ("mix", "max"):
            c = canon_op(op, a, b)
            if depth(c) <= 2:
                found[pstr(c)] = c
    return [found[k] for k in sorted(found)]


def features(a):
    if a[0] == "base":
        return frozenset({("base", a[1])})
    tag = (a[0],)
    return frozenset({tag}) | features(a[1]) | features(a[2])


def is_bd_mix(a) -> bool:
    if a[0] != "mix" or abs(a[3] - 0.5) > 1e-12:
        return False
    return {pstr(a[1]), pstr(a[2])} == {pstr(base("breadth")), pstr(base("depth"))}


def is_target(a) -> bool:
    if a[0] != "max":
        return False
    kids = (a[1], a[2])
    return any(is_bd_mix(k) for k in kids) and any(
        k == base("two_stage") for k in kids)


def contains_intermediate(a) -> bool:
    if is_bd_mix(a):
        return True
    if a[0] == "base":
        return False
    return contains_intermediate(a[1]) or contains_intermediate(a[2])


# ---- reward world -----------------------------------------------------------
def numeric(kind: str, a) -> float:
    if a[0] == "base":
        return OP[kind][a[1]]
    if a[0] == "mix":
        return a[3] * numeric(kind, a[1]) + (1.0 - a[3]) * numeric(kind, a[2])
    return max(numeric(kind, a[1]), numeric(kind, a[2]))


def score(kind: str, a, bonus: bool = True) -> float:
    if kind != "E" or not bonus:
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


def reward(kind: str, mid: str, a, bonus: bool = True) -> float:
    r = random.Random(f"{kind}|{mid}|{pstr(a)}")
    return score(kind, a, bonus) + r.gauss(0.0, NOISE)


def dev_stats(a, dev_salt: str):
    vals = [reward("E", f"{dev_salt}:{i}", a) for i in range(DEV)]
    return statistics.mean(vals), sum(1 for v in vals if v >= SUCCESS)


def held_vector(a, seed_index: int, sealed_salt: str):
    out = []
    for kind in ("A", "B", "C", "D"):
        b = base(BEST_BASE[kind])
        for i in range(HELD):
            out.append(reward(kind, f"{sealed_salt}:{seed_index}:{kind}:{i}", b))
    for i in range(HELD):
        out.append(reward("E", f"{sealed_salt}:{seed_index}:E:{i}", a))
    return out


# ---- search -----------------------------------------------------------------
def fixed_library():
    progs = bases()
    for i in range(len(OPS)):
        for j in range(i, len(OPS)):
            a, b = base(OPS[i]), base(OPS[j])
            progs.append(canon_op("mix", a, b))
            progs.append(canon_op("max", a, b))
    assert len(progs) == BUDGET, len(progs)
    return progs


def full_space():
    seen = {pstr(b): b for b in bases()}
    frontier = list(seen.values())
    for _ in range(2):
        nxt = {}
        for a in frontier:
            for c in children(a):
                nxt[pstr(c)] = c
        for k, c in nxt.items():
            seen.setdefault(k, c)
        frontier = list(nxt.values())
    return [seen[k] for k in sorted(seen)]


def beta_eig(alpha: float, beta: float) -> float:
    def hb(p: float) -> float:
        if p <= 0.0 or p >= 1.0:
            return 0.0
        return -p * math.log2(p) - (1.0 - p) * math.log2(1.0 - p)

    p = alpha / (alpha + beta)
    p1 = (alpha + 1.0) / (alpha + beta + 1.0)
    p0 = alpha / (alpha + beta + 1.0)
    return max(0.0, hb(p) - (p * hb(p1) + (1.0 - p) * hb(p0)))


def jaccard(x, y) -> float:
    u = len(x | y)
    return len(x & y) / u if u else 0.0


def archive_stats(archive, dev_of):
    fam = defaultdict(lambda: [1.0, 1.0])  # Beta(1,1)
    fam_vals = defaultdict(list)
    for a in archive:
        mean, succ = dev_of(a)
        fam[a[0]][0] += succ
        fam[a[0]][1] += DEV - succ
        fam_vals[a[0]].append(mean)
    global_mean = statistics.mean([dev_of(a)[0] for a in archive]) if archive else 0.0
    fam_mean = {k: statistics.mean(v) for k, v in fam_vals.items()}
    return fam, fam_mean, global_mean


def run_search(arm: str, dev_salt: str):
    """Return (trace, selected, archive). Exactly 48 dev evaluations."""
    trace = []
    cache = {}

    def dev_of(a):
        k = pstr(a)
        if k not in cache:
            cache[k] = dev_stats(a, dev_salt)
        return cache[k]

    def evaluate(a, step):
        mean, succ = dev_of(a)
        trace.append({
            "step": step,
            "program": to_json(a),
            "key": pstr(a),
            "dev_mean": mean,
            "dev_successes": succ,
            "dev_n": DEV,
        })
        return mean

    archive = []
    for b in bases():
        evaluate(b, len(trace))
        archive.append(b)

    if arm == "FIXED_MIX":
        for a in fixed_library()[6:]:
            evaluate(a, len(trace))
            archive.append(a)
    elif arm == "RANDOM_MIX":
        rng = random.Random(f"{dev_salt}|random")
        base_keys = {pstr(b) for b in bases()}
        pool = [a for a in full_space() if pstr(a) not in base_keys]
        for a in rng.sample(pool, BUDGET - 6):
            evaluate(a, len(trace))
            archive.append(a)
    else:
        use_generic = arm == "GENERIC"
        while len(trace) < BUDGET:
            in_archive = {pstr(a) for a in archive}
            frontier = {}
            for a in archive:
                for c in children(a):
                    k = pstr(c)
                    if k not in in_archive:
                        frontier[k] = c
            fam, fam_mean, global_mean = archive_stats(archive, dev_of)
            mean_f = {a[0]: statistics.mean([dev_of(x)[0] for x in archive if x[0] == a[0]])
                      for a in archive}
            scored = []
            for k in sorted(frontier):
                c = frontier[k]
                pred = fam_mean.get(c[0], global_mean)
                if use_generic:
                    f = features(c)
                    nov = 1.0 - max((jaccard(f, features(x)) for x in archive), default=0.0)
                    eig = beta_eig(*fam[c[0]])
                    acq = pred + LAMBDA_NOVELTY * nov + LAMBDA_EIG * eig
                else:
                    nov = 0.0
                    eig = 0.0
                    acq = pred
                scored.append((acq, k, c, pred, nov, eig))
            # first max in canonical key order; strict > keeps the smallest key on ties
            best = scored[0]
            for row in scored[1:]:
                if row[0] > best[0]:
                    best = row
            acq, k, c, pred, nov, eig = best
            mean = evaluate(c, len(trace))
            if use_generic:
                trace[-1].update({"predicted_reward": pred, "novelty": nov,
                                  "eig": eig, "acquisition": acq})
            else:
                trace[-1].update({"predicted_reward": pred, "novelty": 0.0,
                                  "eig": 0.0, "acquisition": pred})
            archive.append(c)

    # selected = highest dev_mean, ties by canonical key order
    best_a, best_mean = None, None
    for a in sorted(archive, key=pstr):
        m = dev_of(a)[0]
        if best_mean is None or m > best_mean:
            best_a, best_mean = a, m
    return trace, best_a, archive


def status_gate(st: dict) -> str:
    if st["mde80"] > SESOI:
        return "NULL_UNDERPOWERED"
    if st["mean_diff"] >= SESOI and st["ci95"][0] > 0.0:
        return "PASS"
    if st["mean_diff"] <= -SESOI and st["ci95"][1] < 0.0:
        return "NEGATIVE"
    return "NULL"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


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


def main() -> int:
    t0 = time.time()
    prereg_sha = sha256_file(PREREG)
    salts = json.loads(SALTS_FILE.read_text())
    commitment = json.loads(COMMITMENT.read_text())
    assert prereg_sha == salts["prereg_sha256"] == commitment["prereg_sha256"]
    assert hashlib.sha256(json.dumps(salts, sort_keys=True, separators=(",", ":")).encode()).hexdigest() \
        == commitment["commitment_sha256_of_canonical_salts_json"]
    assert hashlib.sha256(salts["sealed_eval_salt"].encode()).hexdigest() \
        == commitment["sealed_eval_salt_commitment_sha256"]
    search_salts = salts["search_salts"]
    assert len(search_salts) == SEEDS
    sealed_salt = salts["sealed_eval_salt"]

    seed_rows = []
    eval_rows = []
    for si, dev_salt in enumerate(search_salts):
        arms = {}
        for arm in ARMS:
            trace, selected, archive = run_search(arm, dev_salt)
            assert len(trace) == BUDGET, (arm, len(trace))
            hv = held_vector(selected, si, sealed_salt)  # sealed salt: held-out only
            sel_key = pstr(selected)
            for rec in trace:
                rec2 = dict(rec)
                rec2.update({"seed_index": si, "dev_salt": dev_salt, "arm": arm,
                             "selected": rec["key"] == sel_key})
                eval_rows.append(rec2)
            arms[arm] = {
                "selected": to_json(selected),
                "selected_key": sel_key,
                "dev_mean_selected": next(r["dev_mean"] for r in trace if r["key"] == sel_key),
                "archive_has_intermediate": any(contains_intermediate(a) for a in archive),
                "selected_has_intermediate": contains_intermediate(selected),
                "target_hit": is_target(selected),
                "n_evaluations": len(trace),
                "held_mean": statistics.mean(hv),
                "held_vector": hv,
            }
        seed_rows.append({"seed_index": si, "dev_salt": dev_salt, "arms": arms})
        print(f"seed {si + 1}/{SEEDS}", flush=True)

    # ---- paired analysis --------------------------------------------------
    def vec(arm):
        return [r["arms"][arm]["held_mean"] for r in seed_rows]

    contrasts = {}
    for name, treat, ctrl in (
        ("GENERIC_MINUS_NO_NOVELTY", "GENERIC", "NO_NOVELTY"),
        ("GENERIC_MINUS_FIXED_MIX", "GENERIC", "FIXED_MIX"),
        ("GENERIC_MINUS_RANDOM_MIX", "GENERIC", "RANDOM_MIX"),
        ("NO_NOVELTY_MINUS_FIXED_MIX", "NO_NOVELTY", "FIXED_MIX"),
    ):
        st = paired(vec(treat), vec(ctrl))
        st.update({"contrast": f"{treat} - {ctrl}", "sesoi": SESOI,
                   "arm_means": {treat: statistics.mean(vec(treat)),
                                 ctrl: statistics.mean(vec(ctrl))}})
        st["status"] = status_gate(st) if name == "GENERIC_MINUS_NO_NOVELTY" else (
            "PASS" if st["mean_diff"] >= SESOI and st["ci95"][0] > 0 and st["mde80"] <= SESOI
            else "NEGATIVE" if st["mean_diff"] <= -SESOI and st["ci95"][1] < 0 and st["mde80"] <= SESOI
            else "NULL_UNDERPOWERED" if st["mde80"] > SESOI else "NULL")
        contrasts[name] = st

    primary = contrasts["GENERIC_MINUS_NO_NOVELTY"]
    mde_gate = primary["mde80"] <= SESOI
    pass_gate = primary["mean_diff"] >= SESOI and primary["ci95"][0] > 0.0 and mde_gate
    negative_gate = primary["mean_diff"] <= -SESOI and primary["ci95"][1] < 0.0 and mde_gate
    verdict = "PASS" if pass_gate else ("NEGATIVE" if negative_gate else "NULL")

    recovery = {
        arm: {
            "intermediate_in_selected": sum(r["arms"][arm]["selected_has_intermediate"] for r in seed_rows),
            "intermediate_evaluated": sum(r["arms"][arm]["archive_has_intermediate"] for r in seed_rows),
            "target_hit": sum(r["arms"][arm]["target_hit"] for r in seed_rows),
            "seeds": len(seed_rows),
        }
        for arm in ARMS
    }

    gates = {
        "schema": "cain42.ksr51.curriculum_free.gates.v1",
        "status_line": "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED",
        "prereg_sha256": prereg_sha,
        "salt_commitment_sha256": commitment["commitment_sha256_of_canonical_salts_json"],
        "gate_order": ["MDE80 first: mde80 <= 0.05", "then mean_diff >= 0.05", "then ci95_lower > 0"],
        "primary": {
            "contrast": "GENERIC - NO_NOVELTY",
            "mde80": primary["mde80"],
            "mde80_gate_pass": mde_gate,
            "mean_diff": primary["mean_diff"],
            "ci95": primary["ci95"],
            "ci_lower_positive": primary["ci95"][0] > 0.0,
            "effect_ge_sesoi": primary["mean_diff"] >= SESOI,
            "sesoi": SESOI,
            "verdict": verdict,
        },
        "secondary": {k: {"mean_diff": v["mean_diff"], "ci95": v["ci95"],
                          "mde80": v["mde80"], "status": v["status"]}
                      for k, v in contrasts.items() if k != "GENERIC_MINUS_NO_NOVELTY"},
        "recovery": recovery,
        "not_claimed": ["AGI", "established RSI", "Level E", "open-ended generality",
                        "external reproduction"],
        "external_reproduction": "NONE",
        "model_calls": 0,
    }

    meta = {
        "schema": "cain42.ksr51.curriculum_free.run_metadata.v1",
        "status_line": "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED",
        "python": sys.version.split()[0],
        "seeds": SEEDS,
        "arms": list(ARMS),
        "budget_per_arm_per_seed": BUDGET,
        "dev_examples": DEV,
        "held_examples_per_kind": HELD,
        "prereg_sha256": prereg_sha,
        "salt_commitment_sha256": commitment["commitment_sha256_of_canonical_salts_json"],
        "dry_run": False,
        "wall_clock_s": None,
    }

    # ---- write deliverables ----------------------------------------------
    with open(OUT / "raw_evaluations.jsonl", "w") as f:
        for r in eval_rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    with open(OUT / "raw_seed_summary.jsonl", "w") as f:
        for r in seed_rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    (OUT / "paired_stats.json").write_text(json.dumps(
        {"schema": "cain42.ksr51.curriculum_free.paired_stats.v1",
         "sesoi": SESOI, "alpha": 0.05, "power": 0.80,
         "primary": "GENERIC_MINUS_NO_NOVELTY",
         "contrasts": contrasts}, indent=1))
    (OUT / "gates.json").write_text(json.dumps(gates, indent=1))
    meta["wall_clock_s"] = round(time.time() - t0, 2)
    (OUT / "run_metadata.json").write_text(json.dumps(meta, indent=1))

    # manifest + merkle over a fixed deliverable list
    names = [
        "KSR51_CURRICULUM_FREE_PREREG.json", "PREREG_SHA256.txt",
        "SALTS_COMMITMENT.json", "salts.json",
        "raw_evaluations.jsonl", "raw_seed_summary.jsonl",
        "paired_stats.json", "gates.json", "run_metadata.json",
        "KSR51_RESULT.md", "REPRODUCE.md", "verify_offline.py",
    ]
    files = [n for n in names if (OUT / n).exists()]
    leaves = []
    manifest = {"schema": "cain42.ksr51.curriculum_free.manifest.v1",
                "prereg_sha256": prereg_sha,
                "salt_commitment_sha256": commitment["commitment_sha256_of_canonical_salts_json"],
                "files": {}}
    for n in files:
        h = sha256_file(OUT / n)
        manifest["files"][n] = {"sha256": h, "bytes": (OUT / n).stat().st_size}
        leaves.append(h)
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    # include manifest itself in the merkle leaves (not in its own file list)
    leaves.append(sha256_file(OUT / "manifest.json"))
    leaves.sort()
    tree = merkle(leaves)
    (OUT / "merkle_tree.json").write_text(json.dumps(
        {"schema": "cain42.ksr51.curriculum_free.merkle.v1",
         "leaf_definition": "sha256(file bytes), sorted lexicographically",
         "levels": tree, "root": tree[-1][0]}, indent=1))
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")

    print(json.dumps({
        "verdict": verdict,
        "primary": {k: primary[k] for k in ("mean_diff", "ci95", "mde80", "p")},
        "recovery": recovery,
        "merkle_root": tree[-1][0],
        "wall_clock_s": meta["wall_clock_s"],
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
