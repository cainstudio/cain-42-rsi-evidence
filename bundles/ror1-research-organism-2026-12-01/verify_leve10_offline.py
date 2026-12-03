#!/usr/bin/env python3
"""Standalone verifier for LEVEL-E-10. Imports no CAIN code (stdlib only).

It re-checks:
  * the manifest: every declared file's SHA-256 and the Merkle root;
  * every sealed row: balanced accuracy recomputed from the exported truth and
    hypothesis concepts over all 2^12 inputs;
  * that a (salt, family) has one truth per split, and that common-set families
    reuse the final generation's sealed truth;
  * every hypothesis: paired mean, 95% CI, one-sided p, MDE80, wins/losses,
    Holm adjustment and the four-outcome support flag, recomputed from the rows;
  * the generation table and the reported verdict rule.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

FEATURES = 12
SPACE = 1 << FEATURES
FULL = (1 << SPACE) - 1
SESOI = 0.05
GEN_REGIME = ("A", "B", "C", "A", "B", "C")
ARMS = ("FROZEN", "RANDOM", "MATCHED", "LEARNED", "RECURSIVE", "ABLATION", "ADVERSARIAL")
PRIMARY = ("H1_RECURSIVE_gt_MATCHED", "H2_RECURSIVE_gt_FROZEN",
           "H5_COMPOUNDING_gen5_gt_gen2", "H7_GENERALIZATION_heldout")


_MASK_CACHE = {}


def mask(c):
    key = tuple(sorted(c))
    if key in _MASK_CACHE:
        return _MASK_CACHE[key]
    m = 0
    for i in range(SPACE):
        if all((i >> f) & 1 for f in key):
            m |= (1 << i)
    _MASK_CACHE[key] = m
    return m


def bal(h, t):
    th, hh = mask(t), mask(h)
    tp = (th & hh).bit_count()
    fn = (th & ~hh & FULL).bit_count()
    tn = (~th & ~hh & FULL).bit_count()
    fp = (~th & hh & FULL).bit_count()
    sens = tp / (tp + fn) if (tp + fn) else 1.0
    spec = tn / (tn + fp) if (tn + fp) else 1.0
    return 0.5 * (sens + spec)


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    m = sum(d) / n
    sd = (sum((x - m) ** 2 for x in d) / (n - 1)) ** 0.5 if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else float("inf")
    t = m / se if se else 0.0
    p = 0.5 * math.erfc(t / math.sqrt(2)) if se else 1.0
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6),
            "t": round(t, 6), "p_one_sided": p,
            "ci95": [round(m - 1.96 * se, 6), round(m + 1.96 * se, 6)],
            "mde80": round(2.802 * se, 6),
            "required_n": int(math.ceil((2.802 * sd / SESOI) ** 2)) if sd else 0,
            "wins": sum(1 for x in d if x > 0), "losses": sum(1 for x in d if x < 0)}


def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, prev = {}, 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - i) * p))
        out[k] = adj
        prev = adj
    return out


def merkle(files):
    h = hashlib.sha256()
    for name in sorted(files):
        h.update(f"{name}\0{files[name]}\n".encode())
    return h.hexdigest()


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks, fails = [], []

    def ok(name, cond, detail=""):
        checks.append((name, bool(cond), detail))
        if not cond:
            fails.append(name)

    man = json.loads((d / "MANIFEST.json").read_text())
    declared = man["files"]
    actual = {}
    for name, want in declared.items():
        p = d / name
        if not p.exists():
            ok(f"file:{name}", False, "missing")
            continue
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        actual[name] = got
        ok(f"file:{name}", got == want)
    root = (d / "MERKLE_ROOT.txt").read_text().strip()
    ok("merkle", merkle(actual) == root, merkle(actual))

    rep = json.loads((d / "LEVEL_E10_SEALED_RUN_REPORT.json").read_text())
    rows = rep["rows"]
    ok("model_calls_zero", rep.get("model_calls") == 0)
    ok("generations_six", rep.get("generations") == 6)
    ok("arms", tuple(rep.get("arms", [])) == ARMS)
    ok("sesoi", abs(rep.get("sesoi", 0) - SESOI) < 1e-12)
    ok("regime_cycle", tuple(GEN_REGIME) == tuple(rep.get("regime_cycle", [])))

    # every row's balanced accuracy
    bad = 0
    for r in rows:
        if abs(bal(r["hyp"], r["truth"]) - r["util"]) > 2e-6:
            bad += 1
    ok("rows_balanced_accuracy", bad == 0, f"{bad} mismatches of {len(rows)}")

    # truth per (salt, split, family)
    truths = {}
    split_bad = 0
    for r in rows:
        key = (r["salt"], r["gen"], r["family"]) if not str(r["gen"]).startswith("common-") \
            else (r["salt"], "final", r["family"])
        truths.setdefault(key, set()).add(tuple(r["truth"]))
    split_bad = sum(1 for v in truths.values() if len(v) != 1)
    ok("one_truth_per_family", split_bad == 0, f"{split_bad} disagreements")

    # common-set rows must reuse the final generation's sealed truth for the same family
    final_truth = {}
    for r in rows:
        if r["gen"] == 5:
            final_truth[(r["salt"], r["family"])] = tuple(r["truth"])
    bad = 0
    for r in rows:
        if str(r["gen"]).startswith("common-"):
            bad += int(final_truth.get((r["salt"], r["family"])) != tuple(r["truth"]))
    ok("common_set_truth", bad == 0, f"{bad} mismatches")

    def vec(gen, arm):
        return {(r["salt"], r["family"]): r["util"] for r in rows
                if r["arm"] == arm and r["gen"] == gen}

    def pa(a, b, gen=5):
        va, vb = vec(gen, a), vec(gen, b)
        ks = sorted(set(va) & set(vb))
        return paired([va[k] for k in ks], [vb[k] for k in ks])

    def pc(arm, hi, lo):
        a, b = vec(f"common-{hi}", arm), vec(f"common-{lo}", arm)
        ks = sorted(set(a) & set(b))
        return paired([a[k] for k in ks], [b[k] for k in ks])

    expect = {
        "H1_RECURSIVE_gt_MATCHED": pa("RECURSIVE", "MATCHED"),
        "H2_RECURSIVE_gt_FROZEN": pa("RECURSIVE", "FROZEN"),
        "H3_RECURSIVE_gt_RANDOM": pa("RECURSIVE", "RANDOM"),
        "H4_RECURSIVE_gt_ABLATION": pa("RECURSIVE", "ABLATION"),
        "H5_COMPOUNDING_gen5_gt_gen2": pc("RECURSIVE", 5, 2),
        "H6_RECURSIVE_gt_ADVERSARIAL": pa("RECURSIVE", "ADVERSARIAL"),
    }
    va, vb = vec("heldout", "RECURSIVE"), vec("heldout", "MATCHED")
    ks = sorted(set(va) & set(vb))
    expect["H7_GENERALIZATION_heldout"] = paired([va[k] for k in ks], [vb[k] for k in ks])
    adj = holm({k: expect[k]["p_one_sided"] for k in PRIMARY})
    for k, e in expect.items():
        rep_h = rep["hypotheses"].get(k)
        ok(f"hyp_present:{k}", rep_h is not None)
        if not rep_h:
            continue
        for field in ("n", "mean", "ci95", "mde80", "wins", "losses"):
            ok(f"hyp:{k}:{field}", abs(float(rep_h[field][0] if isinstance(rep_h[field], list) else rep_h[field])
                                       - float(e[field][0] if isinstance(e[field], list) else e[field])) < 2e-6)
        ok(f"hyp:{k}:p", abs(rep_h["p_one_sided"] - e["p_one_sided"]) < 1e-9)
        sup = bool(e["mean"] >= SESOI and e["p_one_sided"] < 0.05 and e["wins"] > e["losses"])
        ok(f"hyp:{k}:supported", bool(rep_h["supported"]) == sup)
        if k in PRIMARY:
            ok(f"hyp:{k}:holm", abs(float(rep_h["p_holm"]) - adj[k]) < 1e-9)
            ok(f"hyp:{k}:supported_holm", bool(rep_h["supported_holm"]) == bool(sup and adj[k] < 0.05))

    # generation table
    table = {}
    for arm in ARMS:
        table[arm] = [round(sum(r["util"] for r in rows if r["arm"] == arm and r["gen"] == g)
                            / max(1, sum(1 for r in rows if r["arm"] == arm and r["gen"] == g)), 4)
                      for g in range(6)]
    ok("generation_table", table == rep["generation_table"])

    final = json.loads((d / "LEVEL_E10_FINAL_REPORT.json").read_text())
    primary_pass = all(rep["hypotheses"][k]["supported_holm"] for k in PRIMARY)
    want = ("LEVEL_E_SUPPORTED" if primary_pass else
            ("NOT_SUPPORTED" if not rep["hypotheses"]["H1_RECURSIVE_gt_MATCHED"]["supported_holm"] else "PARTIAL"))
    ok("verdict_rule", final["verdict"] == want, f"{final['verdict']} vs {want}")
    ok("final_matches_run", final["hypotheses"] == rep["hypotheses"])
    ok("status_line", rep.get("status_line") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")

    passed = sum(1 for _, c, _ in checks if c)
    print(f"LEVEL-E-10 verifier: {passed}/{len(checks)} checks passed")
    for n, c, det in checks:
        if not c:
            print(f"FAIL {n} {det}")
    if fails:
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
