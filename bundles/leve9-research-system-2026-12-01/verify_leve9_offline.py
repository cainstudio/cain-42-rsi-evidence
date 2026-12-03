#!/usr/bin/env python3
"""Standalone verifier for LEVEL-E-9. Imports only the Python standard library.

It does not import CAIN code and does not re-execute the withheld engine. It
recomputes, from the exported per-family rows:
  - every summary mean / sd / n,
  - every paired contrast (n, mean, sd, se, t, one-sided p, 95% CI, MDE80,
    required n, wins, losses),
  - Holm correction, every hypothesis support flag, and the verdict rule,
  - compute accounting (480 per campaign, 256 per arm-generation),
  - the adversarial audit means from the exported audit rows,
  - the preregistration/freeze/salt bindings, the file hashes and the Merkle root.

Usage: python3 -I verify_leve9_offline.py [bundle_dir]
"""
from __future__ import annotations
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append((name, detail))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def merkle(hashes):
    layer = [bytes.fromhex(h) for h in sorted(hashes)]
    if not layer:
        return hashlib.sha256(b"").hexdigest()
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            a = layer[i]
            b = layer[i + 1] if i + 1 < len(layer) else a
            nxt.append(hashlib.sha256(b"\x00" + a + b"\x01").digest())
        layer = nxt
    return layer[0].hex()


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    m = mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else float("inf")
    t = m / se if se else 0.0
    p = 0.5 * math.erfc(t / math.sqrt(2)) if se else 1.0
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6),
            "t": round(t, 6), "p_one_sided": p,
            "ci95": [round(m - 1.96 * se, 6), round(m + 1.96 * se, 6)],
            "mde80": round(2.802 * se, 6),
            "required_n": int(math.ceil((2.802 * sd / 0.10) ** 2)) if sd else 0,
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


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    def load(n):
        return json.loads((d / n).read_text())

    # ---- manifest / hashes / merkle ----
    man = load("MANIFEST.json")
    files = man.get("files", {})
    ok = True
    for name, h in files.items():
        fp = d / name
        if not fp.exists():
            ok = False
            check(f"file present: {name}", False)
            continue
        if sha256_bytes(fp.read_bytes()) != h:
            ok = False
    check("manifest file hashes", ok, f"{len(files)} files")
    root = merkle(files.values())
    check("merkle root recomputed", root == man.get("merkle_root"), root[:16])
    check("MERKLE_ROOT.txt matches", (d / "MERKLE_ROOT.txt").read_text().strip() == root)

    rep = load("LEVEL_E9_SEALED_RUN_REPORT.json")
    rows = load("LEVEL_E9_SEALED_ROWS.json")
    audit = load("LEVEL_E9_AUDIT.json")
    arows = load("LEVEL_E9_AUDIT_ROWS.json")
    prereg = load("LEVEL_E9_PREREGISTRATION.json")
    freeze = load("LEVEL_E9_ENGINE_FREEZE.json")
    final = load("LEVEL_E9_FINAL_REPORT.json")
    nfile = load("SEALED_N.json")
    salts = load("SALTS.revealed.json")
    devs = load("LEVEL_E9_DEVIATIONS.json")

    # ---- bindings ----
    pre_sha = sha256_bytes(json.dumps(prereg, sort_keys=True).encode())
    check("prereg hash matches freeze", pre_sha == freeze.get("preregistration_sha256"))
    check("prereg engine hashes == freeze", prereg.get("engine_sha256") == freeze.get("engine_sha256"))
    check("engine source withheld (3 files absent)", not any((d / p).exists() for p in freeze.get("engine_sha256", {})))
    commit = sha256_bytes(json.dumps(salts, sort_keys=True).encode())
    check("salt commitment", commit == freeze.get("salt_commitment") == prereg.get("salt_commitment"), commit[:16])
    check("two sealed salts", len(salts.get("salts", [])) == 2)
    check("status line", final.get("status_line") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    check("model calls = 0", final.get("resources", {}).get("model_calls") == 0 and rep.get("model_calls") == 0)

    # power arithmetic
    sd = nfile["pilot_sd"]
    req = (2.802 * sd / 0.10) ** 2
    check("planned MDE matches pilot sd and n",
          abs(nfile["planned_mde80"] - 2.802 * sd / math.sqrt(2 * nfile["n_per_salt"])) < 5e-4)

    # ---- shape ----
    expected = 2 * 6 * (6 * 360 + 6 * 360 + 360)
    check("row count", len(rows) == expected, f"{len(rows)} == {expected}")
    check("every campaign spends 480", all(r["evals"] == 480 for r in rows))
    check("every arm-generation spends 256", all(v == 256 for v in rep["meta_evals"].values()),
          f"{len(rep['meta_evals'])} keys")
    check("all selected systems are in the declared space",
          all(len(tuple(c)) == 5 for c in rep["selected"].values()))
    check("six generations", rep["generations"] == 6 and len({r["generation"] for r in rows if isinstance(r["generation"], int)}) == 6)

    # ---- recompute summary ----
    arms = ["A_FROZEN", "B_RANDOM", "C_MATCHED", "D_GUIDED", "E_RECURSIVE", "F_DEPTH_RANDOM"]
    got = {}
    for r in rows:
        if isinstance(r["generation"], int):
            got.setdefault((r["salt"], r["generation"], r["arm"]), []).append(r["utility"])
    summ_ok = True
    for (s, g, a), v in got.items():
        key = f"{s}|g{g}|{a}"
        rec = rep["summary"].get(key, {})
        if rec.get("n") != len(v) or abs(rec.get("mean", 1e9) - round(mean(v), 6)) > 1e-6:
            summ_ok = False
    check("summary means recompute", summ_ok, f"{len(got)} cells")

    def vec(gen, arm):
        return {(x["salt"], x["family"]): x["utility"] for x in rows if x["generation"] == gen and x["arm"] == arm}

    def pa(a, b, gen=5):
        ka, kb = vec(gen, a), vec(gen, b)
        ks = sorted(set(ka) & set(kb))
        return paired([ka[k] for k in ks], [kb[k] for k in ks])

    def pc(a, hi, lo):
        h = {(x["salt"], x["family"]): x["utility"] for x in rows if x["generation"] == f"common-{hi}" and x["arm"] == a}
        l = {(x["salt"], x["family"]): x["utility"] for x in rows if x["generation"] == f"common-{lo}" and x["arm"] == a}
        ks = sorted(set(h) & set(l))
        return paired([h[k] for k in ks], [l[k] for k in ks])

    e = {(x["salt"], x["family"]): x["utility"] for x in rows if x["generation"] == "shift" and x["arm"] == "E_RECURSIVE"}
    a = {(x["salt"], x["family"]): x["utility"] for x in rows if x["generation"] == "shift" and x["arm"] == "A_FROZEN"}
    ks = sorted(set(e) & set(a))
    calc = {
        "H1_E_gt_A_frozen": pa("E_RECURSIVE", "A_FROZEN"),
        "H2_E_gt_C_compute_matched": pa("E_RECURSIVE", "C_MATCHED"),
        "H3_E_gt_B_random": pa("E_RECURSIVE", "B_RANDOM"),
        "H4_E_gen6_gt_gen2_recursive": pc("E_RECURSIVE", 5, 2),
        "H5_E_no_negative_transfer": paired([a[k] for k in ks], [e[k] for k in ks]),
        "H6_E_gen6_gt_gen0_total": pc("E_RECURSIVE", 5, 0),
        "H7_E_gt_F_depth_random": pa("E_RECURSIVE", "F_DEPTH_RANDOM"),
    }
    ok = True
    for k, v in calc.items():
        v["supported"] = bool(v["mean"] >= 0.10 and v["p_one_sided"] < 0.05 and v["wins"] > v["losses"])
        rep_h = rep["hypotheses"][k]
        for field in ("n", "mean", "sd", "se", "t", "ci95", "mde80", "required_n", "wins", "losses"):
            if isinstance(v[field], float):
                if abs(v[field] - rep_h[field]) > 5e-4:
                    ok = False
            elif v[field] != rep_h[field]:
                ok = False
        if v["supported"] != rep_h["supported"]:
            ok = False
    check("every hypothesis recomputes", ok)
    adj = holm({k: v["p_one_sided"] for k, v in calc.items()})
    ok = all(abs(adj[k] - rep["hypotheses"][k]["p_holm"]) < 1e-12 for k in calc)
    check("Holm correction recomputes", ok)

    primary = bool(calc["H1_E_gt_A_frozen"]["supported"] and calc["H2_E_gt_C_compute_matched"]["supported"]
                   and calc["H4_E_gen6_gt_gen2_recursive"]["supported"] and audit["all_ok"])
    verdict = "SUPPORTED" if primary else ("PARTIAL" if calc["H1_E_gt_A_frozen"]["supported"] else "NOT_SUPPORTED")
    check("verdict rule", verdict == final["verdict"], verdict)
    check("primary gate", final["primary_gate_passed"] == primary)

    # ---- audit recompute ----
    null = {}
    for r in arows["null_rows"]:
        null.setdefault(r["arm"], []).append(r["utility"])
    audit_ok = True
    for arm, v in null.items():
        if abs(mean(v) - audit["null_calibration"][arm]["mean_utility"]) > 1e-5:
            audit_ok = False
    check("null calibration recomputes", audit_ok)
    perm = {}
    for r in arows["permutation_rows"]:
        perm.setdefault(r["arm"], {"o": [], "p": []})
        perm[r["arm"]]["o"].append(r["observed"])
        perm[r["arm"]]["p"].append(r["permuted"])
    audit_ok = True
    for arm, v in perm.items():
        if abs(mean(v["o"]) - audit["label_permutation"][arm]["observed_mean"]) > 1e-5:
            audit_ok = False
        if abs(mean(v["p"]) - audit["label_permutation"][arm]["permuted_mean"]) > 1e-5:
            audit_ok = False
    check("label-permutation means recompute", audit_ok)
    check("audit all_ok declared", audit["all_ok"] is True)
    check("determinism record", audit["determinism"]["checked"] == 144 and not audit["determinism"]["mismatches"])

    # ---- generation table ----
    gen_ok = True
    for arm in arms:
        for g in range(6):
            m = round(mean([x["utility"] for x in rows if x["generation"] == g and x["arm"] == arm]), 4)
            if abs(m - final["generation_table"][arm][g]) > 1e-4:
                gen_ok = False
    check("generation table recomputes", gen_ok)

    # ---- baseline / benchmark presence ----
    base = load("LEVEL_E9_BASELINE.json")
    bench = load("LEVEL_E9_BENCHMARK.json")
    check("baseline is immutable evidence (registry + bottlenecks)",
          isinstance(base.get("canonical_registry"), dict) and len(base.get("bottlenecks", [])) >= 5)
    check("benchmark has definitions and raw values",
          len(bench.get("definitions", {})) >= 8 and "generation_yield" in bench.get("values", {}))
    check("deviations disclosed", len(devs.get("deviations", [])) >= 3)

    print(f"\n{len(PASS)}/{len(PASS) + len(FAIL)} checks passed")
    if FAIL:
        print("FAILED:", [n for n, _ in FAIL])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
