#!/usr/bin/env python3
"""Standalone verifier for ROR-3 / LEVEL-E-10C. Imports no CAIN code (stdlib only)."""
import hashlib, json, math, sys
from pathlib import Path

SPACE = 1 << 12; FULL = (1 << SPACE) - 1; SESOI = 0.05; GENS = 6
ARMS = ("FROZEN", "MATCHED", "REC_P3", "REC_I3")
PRIMARY = ("H1_REC_P3_gt_MATCHED", "H2_REC_I3_gt_MATCHED", "H3_REC_I3_gt_REC_P3")
CACHE = {}


def mask(c):
    k = tuple(sorted(c))
    if k in CACHE: return CACHE[k]
    m = 0
    for i in range(SPACE):
        if all((i >> f) & 1 for f in k): m |= (1 << i)
    CACHE[k] = m; return m


def bal(h, t):
    th, hh = mask(t), mask(h)
    tp = (th & hh).bit_count(); fn = (th & ~hh & FULL).bit_count()
    tn = (~th & ~hh & FULL).bit_count(); fp = (~th & hh & FULL).bit_count()
    se = tp / (tp + fn) if (tp + fn) else 1.0
    sp = tn / (tn + fp) if (tn + fp) else 1.0
    return 0.5 * (se + sp)


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]; n = len(d); m = sum(d) / n
    sd = (sum((x - m) ** 2 for x in d) / (n - 1)) ** 0.5
    se = sd / math.sqrt(n); t = m / se if se else 0.0
    p = 0.5 * math.erfc(t / math.sqrt(2)) if se else 1.0
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6), "t": round(t, 6),
            "p_one_sided": p, "ci95": [round(m - 1.96 * se, 6), round(m + 1.96 * se, 6)],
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
    for n in sorted(files): h.update(f"{n}\0{files[n]}\n".encode())
    return h.hexdigest()


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks = []; fails = []

    def ok(n, c, det=""):
        checks.append((n, bool(c), det))
        if not c: fails.append(n)

    man = json.loads((d / "MANIFEST.json").read_text()); actual = {}
    for n, w in man["files"].items():
        p = d / n
        if not p.exists(): ok(f"file:{n}", False, "missing"); continue
        g = hashlib.sha256(p.read_bytes()).hexdigest(); actual[n] = g; ok(f"file:{n}", g == w)
    ok("merkle", merkle(actual) == (d / "MERKLE_ROOT.txt").read_text().strip())

    rep = json.loads((d / "LEVEL_E10C_SEALED_RUN_REPORT.json").read_text()); rows = rep["rows"]
    ok("model_calls_zero", rep.get("model_calls") == 0)
    ok("generations_six", rep.get("generations") == 6)
    ok("arms", tuple(rep.get("arms", [])) == ARMS)
    ok("sesoi", abs(rep.get("sesoi", 0) - SESOI) < 1e-12)
    ok("rows_balanced_accuracy", all(abs(bal(r["hyp"], r["truth"]) - r["util"]) <= 2e-6 for r in rows))
    truths = {}
    for r in rows:
        key = (r["salt"], "final", r["family"]) if str(r["gen"]).startswith("common-") else (r["salt"], r["gen"], r["family"])
        truths.setdefault(key, set()).add(tuple(r["truth"]))
    ok("one_truth_per_family", all(len(v) == 1 for v in truths.values()))
    final_truth = {(r["salt"], r["family"]): tuple(r["truth"]) for r in rows if r["gen"] == 5}
    ok("common_set_truth", all(final_truth.get((r["salt"], r["family"])) == tuple(r["truth"])
                               for r in rows if str(r["gen"]).startswith("common-")))

    def vec(gen, arm): return {(r["salt"], r["family"]): r["util"] for r in rows if r["arm"] == arm and r["gen"] == gen}

    def pa(a, b):
        va, vb = vec(5, a), vec(5, b); ks = sorted(set(va) & set(vb))
        return paired([va[k] for k in ks], [vb[k] for k in ks])

    def pc(arm, hi, lo):
        a, b = vec(f"common-{hi}", arm), vec(f"common-{lo}", arm); ks = sorted(set(a) & set(b))
        return paired([a[k] for k in ks], [b[k] for k in ks])

    exp = {"H1_REC_P3_gt_MATCHED": pa("REC_P3", "MATCHED"),
           "H2_REC_I3_gt_MATCHED": pa("REC_I3", "MATCHED"),
           "H3_REC_I3_gt_REC_P3": pa("REC_I3", "REC_P3"),
           "H4_COMPOUND_I3_gen5_gt_gen2": pc("REC_I3", 5, 2),
           "H5_COMPOUND_P3_gen5_gt_gen2": pc("REC_P3", 5, 2)}
    for arm, key in (("REC_I3", "H6_HELDOUT_I3"), ("REC_P3", "H7_HELDOUT_P3")):
        va, vb = vec("heldout", arm), vec("heldout", "MATCHED"); ks = sorted(set(va) & set(vb))
        exp[key] = paired([va[k] for k in ks], [vb[k] for k in ks])
    adj = holm({k: exp[k]["p_one_sided"] for k in PRIMARY})
    for k, e in exp.items():
        rh = rep["hypotheses"].get(k); ok(f"hyp_present:{k}", rh is not None)
        if not rh: continue
        for f in ("n", "mean", "ci95", "mde80", "wins", "losses"):
            x = rh[f][0] if isinstance(rh[f], list) else rh[f]; y = e[f][0] if isinstance(e[f], list) else e[f]
            ok(f"hyp:{k}:{f}", abs(float(x) - float(y)) < 2e-6)
        ok(f"hyp:{k}:p", abs(rh["p_one_sided"] - e["p_one_sided"]) < 1e-9)
        sup = bool(e["mean"] >= SESOI and e["p_one_sided"] < 0.05 and e["wins"] > e["losses"])
        ok(f"hyp:{k}:supported", bool(rh["supported"]) == sup)
        if k in PRIMARY:
            ok(f"hyp:{k}:holm", abs(float(rh["p_holm"]) - adj[k]) < 1e-9)
            ok(f"hyp:{k}:supported_holm", bool(rh["supported_holm"]) == bool(sup and adj[k] < 0.05))

    table = {}
    for a in ARMS:
        table[a] = []
        for g in range(GENS):
            v = [r["util"] for r in rows if r["arm"] == a and r["gen"] == g]
            table[a].append(round(sum(v) / max(1, len(v)), 4))
    ok("generation_table", table == rep["generation_table"])

    h = rep["hypotheses"]
    i3 = h["H2_REC_I3_gt_MATCHED"]["supported_holm"]; p3 = h["H1_REC_P3_gt_MATCHED"]["supported_holm"]
    diff = h["H3_REC_I3_gt_REC_P3"]["supported_holm"]
    want = ("EFFECT_REPLICATED_UNDER_BOTH" if (i3 and p3) else
            "UNPAIRED_EFFECT_ONLY" if i3 else
            "PAIRED_EFFECT_ONLY" if p3 else "NOT_REPLICATED")
    ok("verdict_rule", rep["verdict"] == want, f"{rep['verdict']} vs {want}")

    passed = sum(1 for _, c, _ in checks if c)
    print(f"ROR-3 verifier: {passed}/{len(checks)} checks passed")
    for n, c, det in checks:
        if not c: print(f"FAIL {n} {det}")
    if fails: sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
