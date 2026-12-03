#!/usr/bin/env python3
"""Standalone verifier for ROR-2 / LEVEL-E-10B. Imports no CAIN code (stdlib only)."""
import hashlib
import json
import math
import sys
from pathlib import Path

FEATURES = 12
SPACE = 1 << FEATURES
FULL = (1 << SPACE) - 1
SESOI = 0.05
GENS = 9
ARMS = ("FROZEN", "RANDOM", "MATCHED", "LEARNED", "RECURSIVE", "ABLATION", "ADVERSARIAL")
PRIMARY = ("H1_gen8_gt_gen5_third_visit", "H2_gen5_gt_gen2_second_visit",
           "H3_gen8_gt_MATCHED", "H8_heldout_regime_D")
CACHE = {}


def mask(c):
    k = tuple(sorted(c))
    if k in CACHE:
        return CACHE[k]
    m = 0
    for i in range(SPACE):
        if all((i >> f) & 1 for f in k):
            m |= (1 << i)
    CACHE[k] = m
    return m


def bal(h, t):
    th, hh = mask(t), mask(h)
    tp = (th & hh).bit_count(); fn = (th & ~hh & FULL).bit_count()
    tn = (~th & ~hh & FULL).bit_count(); fp = (~th & hh & FULL).bit_count()
    se = tp / (tp + fn) if (tp + fn) else 1.0
    sp = tn / (tn + fp) if (tn + fp) else 1.0
    return 0.5 * (se + sp)


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d); m = sum(d) / n
    sd = (sum((x - m) ** 2 for x in d) / (n - 1)) ** 0.5
    se = sd / math.sqrt(n); t = m / se if se else 0.0
    p = 0.5 * math.erfc(t / math.sqrt(2)) if se else 1.0
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6),
            "t": round(t, 6), "p_one_sided": p,
            "ci95": [round(m - 1.96 * se, 6), round(m + 1.96 * se, 6)],
            "mde80": round(2.802 * se, 6),
            "required_n": int(math.ceil((2.802 * sd / SESOI) ** 2)) if sd else 0,
            "wins": sum(1 for x in d if x > 0), "losses": sum(1 for x in d if x < 0)}


def holm(pv):
    it = sorted(pv.items(), key=lambda kv: kv[1]); m = len(it); out = {}; prev = 0.0
    for i, (k, p) in enumerate(it):
        a = min(1.0, max(prev, (m - i) * p)); out[k] = a; prev = a
    return out


def merkle(files):
    h = hashlib.sha256()
    for n in sorted(files):
        h.update(f"{n}\0{files[n]}\n".encode())
    return h.hexdigest()


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []; fails = []

    def ok(n, c, det=""):
        checks.append((n, bool(c), det))
        if not c:
            fails.append(n)

    man = json.loads((d / "MANIFEST.json").read_text())
    actual = {}
    for n, w in man["files"].items():
        p = d / n
        if not p.exists():
            ok(f"file:{n}", False, "missing"); continue
        g = hashlib.sha256(p.read_bytes()).hexdigest(); actual[n] = g
        ok(f"file:{n}", g == w)
    root = (d / "MERKLE_ROOT.txt").read_text().strip()
    ok("merkle", merkle(actual) == root, merkle(actual))

    rep = json.loads((d / "LEVEL_E10B_SEALED_RUN_REPORT.json").read_text())
    rows = rep["rows"]
    ok("model_calls_zero", rep.get("model_calls") == 0)
    ok("generations_nine", rep.get("generations") == 9)
    ok("arms", tuple(rep.get("arms", [])) == ARMS)
    ok("sesoi", abs(rep.get("sesoi", 0) - SESOI) < 1e-12)
    ok("regime_cycle", rep.get("regime_cycle") == ["A", "B", "C"] * 3)

    bad = sum(1 for r in rows if abs(bal(r["hyp"], r["truth"]) - r["util"]) > 2e-6)
    ok("rows_balanced_accuracy", bad == 0, f"{bad}/{len(rows)}")

    truths = {}
    for r in rows:
        key = (r["salt"], "final", r["family"]) if str(r["gen"]).startswith("common-") \
            else (r["salt"], r["gen"], r["family"])
        truths.setdefault(key, set()).add(tuple(r["truth"]))
    ok("one_truth_per_family", all(len(v) == 1 for v in truths.values()))

    final_truth = {(r["salt"], r["family"]): tuple(r["truth"]) for r in rows if r["gen"] == 8}
    ok("common_set_truth", all(final_truth.get((r["salt"], r["family"])) == tuple(r["truth"])
                               for r in rows if str(r["gen"]).startswith("common-")))

    def vec(gen, arm):
        return {(r["salt"], r["family"]): r["util"] for r in rows if r["arm"] == arm and r["gen"] == gen}

    def pa(a, b, gen=8):
        va, vb = vec(gen, a), vec(gen, b); ks = sorted(set(va) & set(vb))
        return paired([va[k] for k in ks], [vb[k] for k in ks])

    def pc(arm, hi, lo):
        a, b = vec(f"common-{hi}", arm), vec(f"common-{lo}", arm); ks = sorted(set(a) & set(b))
        return paired([a[k] for k in ks], [b[k] for k in ks])

    exp = {
        "H1_gen8_gt_gen5_third_visit": pc("RECURSIVE", 8, 5),
        "H2_gen5_gt_gen2_second_visit": pc("RECURSIVE", 5, 2),
        "H3_gen8_gt_MATCHED": pa("RECURSIVE", "MATCHED"),
        "H4_gen8_gt_FROZEN": pa("RECURSIVE", "FROZEN"),
        "H5_gen8_gt_ABLATION": pa("RECURSIVE", "ABLATION"),
        "H6_gen8_gt_RANDOM": pa("RECURSIVE", "RANDOM"),
        "H7_gen8_gt_ADVERSARIAL": pa("RECURSIVE", "ADVERSARIAL"),
    }
    va, vb = vec("heldout", "RECURSIVE"), vec("heldout", "MATCHED"); ks = sorted(set(va) & set(vb))
    exp["H8_heldout_regime_D"] = paired([va[k] for k in ks], [vb[k] for k in ks])
    adj = holm({k: exp[k]["p_one_sided"] for k in PRIMARY})
    for k, e in exp.items():
        rh = rep["hypotheses"].get(k); ok(f"hyp_present:{k}", rh is not None)
        if not rh:
            continue
        for f in ("n", "mean", "ci95", "mde80", "wins", "losses"):
            x = rh[f][0] if isinstance(rh[f], list) else rh[f]
            y = e[f][0] if isinstance(e[f], list) else e[f]
            ok(f"hyp:{k}:{f}", abs(float(x) - float(y)) < 2e-6)
        ok(f"hyp:{k}:p", abs(rh["p_one_sided"] - e["p_one_sided"]) < 1e-9)
        sup = bool(e["mean"] >= SESOI and e["p_one_sided"] < 0.05 and e["wins"] > e["losses"])
        ok(f"hyp:{k}:supported", bool(rh["supported"]) == sup)
        if k in PRIMARY:
            ok(f"hyp:{k}:holm", abs(float(rh["p_holm"]) - adj[k]) < 1e-9)
            ok(f"hyp:{k}:supported_holm", bool(rh["supported_holm"]) == bool(sup and adj[k] < 0.05))

    table = {}
    for arm in ARMS:
        table[arm] = []
        for g in range(GENS):
            v = [r["util"] for r in rows if r["arm"] == arm and r["gen"] == g]
            table[arm].append(round(sum(v) / max(1, len(v)), 4))
    ok("generation_table", table == rep["generation_table"])

    h = rep["hypotheses"]
    want = ("COMPOUNDING_CONTINUES" if (h["H1_gen8_gt_gen5_third_visit"]["supported_holm"]
                                        and h["H3_gen8_gt_MATCHED"]["supported_holm"]
                                        and h["H8_heldout_regime_D"]["supported_holm"])
            else ("PLATEAU_AFTER_SECOND_VISIT" if (h["H2_gen5_gt_gen2_second_visit"]["supported_holm"]
                                                   and h["H3_gen8_gt_MATCHED"]["supported_holm"])
                  else "NOT_SUPPORTED"))
    ok("verdict_rule", rep["verdict"] == want, f"{rep['verdict']} vs {want}")

    passed = sum(1 for _, c, _ in checks if c)
    print(f"ROR-2 verifier: {passed}/{len(checks)} checks passed")
    for n, c, det in checks:
        if not c:
            print(f"FAIL {n} {det}")
    if fails:
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
