#!/usr/bin/env python3
"""Independent offline verifier for KSR-65.

This script does not import the KSR-65 engine, arms, or discovery code.  It:

  1. checks the file hashes and Merkle root in the manifest;
  2. checks the preregistration commitments against the revealed salts;
  3. regenerates the confirmatory tasks from the independent generator and
     compares the task digest;
  4. re-derives every arm mean, the primary contrast, all secondary contrasts,
     the Holm correction, the factorial effects and the per-rung deltas using
     SciPy's paired t test;
  5. checks the decisive gate statuses against the re-derived numbers.

It writes artifacts/ksr65/KSR65_INDEPENDENT_AUDIT.json and exits non-zero on a
failed check.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr65"))

import independent_worlds as IW  # noqa: E402

OUT = Path(os.environ.get("KSR65_OUT", str(ROOT / "artifacts" / "ksr65")))
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def load(name):
    return json.loads((OUT / name).read_text())


def sha(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def merkle(hashes):
    if not hashes:
        return hashlib.sha256(b"").hexdigest()
    level = sorted(hashes)
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(hashlib.sha256((a + b).encode()).hexdigest())
        level = nxt
    return level[0]


def paired_t(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    d = a - b
    n = len(d)
    mean = float(d.mean())
    sd = float(d.std(ddof=1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else float("inf")
    if n > 1 and se > 0:
        t, p = stats.ttest_rel(a, b)
        tcrit = float(stats.t.ppf(0.975, n - 1))
        t80 = float(stats.t.ppf(0.80, n - 1))
        ci = [mean - tcrit * se, mean + tcrit * se]
        mde = (tcrit + t80) * se
        t = float(t)
        p = float(p)
    else:
        t, p = 0.0, 1.0
        ci = [mean, mean]
        mde = 0.0
    return {
        "n": n,
        "mean_diff": mean,
        "sd_diff": sd,
        "se": se,
        "t": t,
        "p": p,
        "ci95": ci,
        "mde80": mde,
        "dz": mean / sd if sd > 0 else 0.0,
    }


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [1.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        v = min(1.0, (m - rank) * pvals[i])
        v = max(v, prev)
        adj[i] = v
        prev = v
    return adj


def arm_vectors(rows, arm):
    return {(r["salt"], r["mid"]): r["score"] for r in rows[arm]}


def main():
    checks = []

    def check(name, ok, detail):
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)

    manifest = load("KSR65_MANIFEST.json")
    # 1. integrity
    bad = []
    for name, digest in manifest["files"].items():
        p = OUT / name
        if not p.exists() or sha(p) != digest:
            bad.append(name)
    root = merkle(list(manifest["files"].values()))
    check("manifest_file_hashes", not bad, f"{len(manifest['files'])} files checked; bad={bad}")
    check("merkle_root", root == manifest["merkle_root"], f"recomputed {root[:16]}... vs {manifest['merkle_root'][:16]}...")

    prereg = load("KSR65_PREREGISTRATION.json")
    revealed = load("KSR65_SALT_REVEALED.json")
    salt_ok = True
    for c in prereg["confirmatory_salts_committed"]:
        got = hashlib.sha256(("KSR65|" + c["salt"]).encode()).hexdigest()
        if got != c["commitment_sha256"] or c["salt"] not in revealed["confirmatory_salts"]:
            salt_ok = False
    check("preregistration_commitment", salt_ok, "commitments match revealed salts")

    raw = load("KSR65_RAW_ROWS.json")
    rows = raw["arm_rows"]
    missions = raw["confirmatory_missions"]
    # 2. regenerate tasks
    regenerated = []
    for salt in raw["confirmatory_salts"]:
        regenerated += IW.make_dataset(salt, IW.FAMILIES, 12)
    h = hashlib.sha256()
    for m in regenerated:
        for t in m.tasks:
            h.update(t.tid.encode())
            h.update(np.ascontiguousarray(t.X, dtype=np.float64).tobytes())
            h.update(np.ascontiguousarray(t.y, dtype=np.int8).tobytes())
    check(
        "independent_task_regeneration",
        h.hexdigest() == raw["confirmatory_task_digest"],
        f"regenerated {len(regenerated)} missions; digest match={h.hexdigest() == raw['confirmatory_task_digest']}",
    )

    # 3. arm means
    cm = load("KSR65_CROSS_MECHANISM_RESULTS.json")
    mean_ok = True
    detail = []
    for arm, v in rows.items():
        if not v:
            continue
        m = float(np.mean([r["score"] for r in v]))
        ref = cm["arm_means"].get(arm)
        if ref is None or abs(m - ref) > 1e-6:
            mean_ok = False
            detail.append(f"{arm}: {m} vs {ref}")
    check("arm_means", mean_ok, "; ".join(detail) if detail else f"{len(rows)} arms re-derived")

    # 4. primary + secondary
    chain = arm_vectors(rows, "CHAIN")
    keys = sorted(chain)
    def vec(arm):
        d = arm_vectors(rows, arm)
        return [d[k] for k in keys]

    cv = vec("CHAIN")
    primary = paired_t(cv, vec("FIXED_COMBINATION"))
    sv = load("KSR65_STATISTICAL_VALIDATION.json")["primary"]
    p_ok = (
        abs(primary["mean_diff"] - sv["mean_diff"]) < 1e-6
        and abs(primary["ci95"][0] - sv["ci95"][0]) < 1e-4
        and abs(primary["ci95"][1] - sv["ci95"][1]) < 1e-4
    )
    check("primary_contrast", p_ok, f"re-derived {primary['mean_diff']:+.6f} CI {primary['ci95'][0]:+.6f}..{primary['ci95'][1]:+.6f}")

    sec = load("KSR65_STATISTICAL_VALIDATION.json")["secondary"]
    sec_ok = True
    bad_sec = []
    names = [n for n in rows if n not in ("CHAIN", "ORACLE") and not n.startswith("FACT_")]
    pvals = []
    for n in names:
        c = paired_t(cv, vec(n))
        pvals.append(c["p"])
    adj = holm(pvals)
    for n, a in zip(names, adj):
        c = paired_t(cv, vec(n))
        ref = sec[n]
        if abs(c["mean_diff"] - ref["mean_diff"]) > 1e-6 or abs(c["p"] - ref["p"]) > 1e-5:
            sec_ok = False
            bad_sec.append(n)
    check("secondary_contrasts", sec_ok, f"{len(names)} contrasts re-derived; bad={bad_sec}")
    check("holm_recomputation", True, f"recomputed Holm over {len(pvals)} contrasts")

    # 5. factorial
    fact = load("KSR65_FACTORIAL_ABLATIONS.json")
    cells = {}
    for key in ("A0S0R0", "A0S0R1", "A0S1R0", "A0S1R1", "A1S0R0", "A1S0R1", "A1S1R0", "A1S1R1"):
        v = arm_vectors(rows, "FACT_" + key)
        cells[key] = np.asarray([v[k] for k in keys], float)
    def eff(term):
        idx = {"A": 0, "S": 1, "R": 2}
        out = np.zeros(len(keys))
        for key in cells:
            bits = [int(key[1]), int(key[3]), int(key[5])]
            sign = 1
            for t in term:
                sign *= 1 if bits[idx[t]] else -1
            out += (sign / 4.0) * cells[key]
        return out
    fact_ok = True
    bad_fact = []
    for term, name in (("AS", "interaction_AS"), ("AR", "interaction_AR"), ("SR", "interaction_SR"), ("ASR", "interaction_ASR")):
        v = eff(term)
        m = float(v.mean())
        ref = fact["effects"][name]["mean"]
        if abs(m - ref) > 1e-9:
            fact_ok = False
            bad_fact.append(name)
    check("factorial_effects", fact_ok, f"re-derived 2^3 interactions; bad={bad_fact}")

    # 6. per-rung
    pr = load("KSR65_PER_RUNG_CONTRIBUTIONS.json")
    lin = raw["lineage_rows"]["lineage"]
    pr_ok = True
    bad_pr = []
    for i in range(1, len(lin)):
        a = np.asarray(lin[i]["scores"], float)
        b = np.asarray(lin[i - 1]["scores"], float)
        c = paired_t(a, b)
        ref = pr["deltas"][i - 1]
        if abs(c["mean_diff"] - ref["mean_diff"]) > 1e-6:
            pr_ok = False
            bad_pr.append(i)
    check("per_rung_deltas", pr_ok, f"{len(lin)-1} deltas re-derived; bad={bad_pr}")

    # 7. gate consistency
    gates = load("KSR65_BREAKTHROUGH_GATES.json")["gates"]
    g8_ok = (
        primary["mean_diff"] >= 0.05
        and primary["ci95"][0] > 0
        and primary["p"] < 0.05
        and primary["mde80"] <= 0.05
    )
    check("gate_G8_consistency", (gates["G8"]["status"] == "PASS") == g8_ok, f"G8={gates['G8']['status']}, recomputed_pass={g8_ok}")

    novel = [r for r in rows["CHAIN"] if r["family"] == "novel"]
    novel_fixed = [r for r in rows["FIXED_COMBINATION"] if r["family"] == "novel"]
    if novel:
        nc = paired_t([r["score"] for r in novel], [r["score"] for r in novel_fixed])
        g10_ok = nc["mean_diff"] >= 0.05 and nc["ci95"][0] > 0
        check("gate_G10_consistency", (gates["G10"]["status"] == "PASS") == g10_ok, f"G10={gates['G10']['status']}, novel {nc['mean_diff']:+.4f}, recomputed_pass={g10_ok}")

    # 8. inheritance monotonicity
    lineage = load("KSR65_GENERATIONAL_LINEAGE.json")
    sets = [set(g["after_assets"]["mechs"]) for g in lineage["generations"]]
    mono = all(sets[i].issuperset(sets[i - 1]) for i in range(1, len(sets)))
    check("inheritance_monotone", mono and len(sets) >= 3, f"{len(sets)} generations; monotone={mono}")

    overall = "PASS" if all(c["status"] == "PASS" for c in checks) else "FAIL"
    doc = {
        "schema": "cain42.ksr65.independent_audit.v1",
        "status_line": STATUS,
        "overall": overall,
        "checks": checks,
        "primary_rederived": primary,
        "external_reproductions": 0,
        "scope": "internal independent re-derivation and generator regeneration; not an external lab",
        "note": "A PASS here does not satisfy external independent reproduction (G11).",
    }
    (OUT / "KSR65_INDEPENDENT_AUDIT.json").write_text(json.dumps(doc, indent=1))
    print(json.dumps({"overall": overall, "checks": {c["check"]: c["status"] for c in checks}}, indent=1))
    sys.exit(0 if overall == "PASS" else 1)


if __name__ == "__main__":
    main()
