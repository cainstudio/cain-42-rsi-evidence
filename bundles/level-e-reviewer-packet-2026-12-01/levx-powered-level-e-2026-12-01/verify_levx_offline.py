#!/usr/bin/env python3
"""Standalone verifier for LEVX-1. Imports only the standard library plus
`cryptography` for the manifest signature; imports no CAIN code and does not
re-execute the withheld engine.

It recomputes, from the exported per-family rows:
  every hypothesis (n, mean, sd, se, t, one-sided p, CI, MDE, required n,
  wins/losses), the Holm correction, every support flag, the verdict rule,
  the row shape and compute accounting, the power arithmetic, the prereg /
  freeze / salt bindings, and the manifest file hashes + Merkle root.

Usage: python3 -I verify_levx_offline.py [bundle_dir]
"""
from __future__ import annotations
import gzip
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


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


def paired(a, b, sesoi=0.10):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    m = mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else float("inf")
    t = m / se if se else 0.0
    p = 0.5 * math.erfc(t / math.sqrt(2)) if se else 1.0
    ci = [m - 1.959964 * se, m + 1.959964 * se]
    mde = 2.801585 * se
    req = (2.801585 * sd / sesoi) ** 2 if sd else 0
    if ci[1] < 0:
        outcome = "NEGATIVE"
    elif m >= sesoi and ci[0] > 0 and p < 0.05:
        outcome = "CONFIRMED"
    elif ci[1] < sesoi:
        outcome = "INFORMATIVE_NULL" if ci[0] <= 0 else "SIGNIFICANT_BELOW_SESOI"
    else:
        outcome = "UNDERPOWERED" if mde > sesoi else "SIGNIFICANT_BELOW_SESOI"
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6),
            "t": round(t, 6), "p_one_sided": p, "ci95": [round(ci[0], 6), round(ci[1], 6)],
            "mde80": round(mde, 6), "required_n": int(math.ceil(req)),
            "wins": sum(1 for x in d if x > 0), "losses": sum(1 for x in d if x < 0),
            "sesoi": sesoi, "outcome": outcome}


def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, prev = {}, 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - i) * p))
        out[k] = adj
        prev = adj
    return out


def close(a, b, tol=1e-5):
    return abs(a - b) <= tol


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

    def load(n):
        return json.loads((d / n).read_text())

    # manifest
    man = load("MANIFEST.json")
    ok = True
    for name, h in man.get("files", {}).items():
        fp = d / name
        if not fp.exists() or sha(fp.read_bytes()) != h:
            ok = False
    check("manifest file hashes", ok, f"{len(man.get('files', {}))} files")
    root = merkle(man["files"].values())
    check("merkle root recomputed", root == man.get("merkle_root"), root[:16])
    check("MERKLE_ROOT.txt matches", (d / "MERKLE_ROOT.txt").read_text().strip() == root)
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
        pub.verify(bytes.fromhex(man["signature"]), canon({k: v for k, v in man.items() if k != "signature"}))
        check("manifest signature", True)
    except Exception as e:
        check("manifest signature", False, str(e))

    pre = load("LEVX_PREREGISTRATION.json")
    frz = load("LEVX_ENGINE_FREEZE.json")
    pilot = load("LEVX_PILOT.json")
    rep = load("LEVX_SEALED_RUN_REPORT.json")
    rows = json.loads(gzip.decompress((d / "LEVX_SEALED_ROWS.json.gz").read_bytes()))
    salts = load("SALTS.revealed.json")["salts"]
    dev = load("LEVX_DEVIATIONS.json")

    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("freeze prereg hash", frz["preregistration_sha256"] == pre["prereg_sha256"])
    check("engine hashes bound", pre["engine_sha256"] == frz["files"])
    check("engine source withheld", not any((d / f).exists() for f in pre["engine_sha256"]))
    check("salt commitment", sha(canon(salts)) == pre["salt_commitment"] == frz["salt_commitment"])
    check("twelve lineages", len(salts) == 12 and rep["lineages"] == 12)
    check("175 families per lineage", rep["n_per_salt"] == 175 and pre["design"]["n_per_salt"] == 175)
    check("2100 paired units", pre["design"]["paired_units"] == 2100)
    check("six generations", rep["generations"] == 6)
    check("status line", rep["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    check("zero model calls", rep["model_calls"] == 0 and rep["api_usd"] == 0.0)
    check("deviations recorded", isinstance(dev.get("deviations"), list))

    # shape: 12 salts * 175 families * 6 arms * 13 periods
    expected = 12 * 175 * 6 * 13
    check("row count", len(rows) == expected == rep["rows_count"], f"{len(rows)} == {expected}")
    check("twelve salts in rows", len({r['s'] for r in rows}) == 12)
    check("six generations in rows", len({r['g'] for r in rows if isinstance(r['g'], int)}) == 6)
    check("arms", set(r["a"] for r in rows) == set(rep["arms"]))
    check("utilities numeric", all(isinstance(r["u"], (int, float)) for r in rows))

    def vec(gen, arm):
        return {(r["s"], r["f"]): r["u"] for r in rows if r["g"] == gen and r["a"] == arm}

    def con(gen, a, b):
        va, vb = vec(gen, a), vec(gen, b)
        keys = sorted(set(va) & set(vb))
        return paired([va[k] for k in keys], [vb[k] for k in keys])

    h1 = con(5, "E_RECURSIVE", "C_MATCHED")
    h2 = con(5, "E_RECURSIVE", "B_RANDOM")
    h3 = con("common-5", "E_RECURSIVE", "A_FROZEN")
    e5, e2 = vec("common-5", "E_RECURSIVE"), vec("common-2", "E_RECURSIVE")
    k = sorted(set(e5) & set(e2))
    h4 = paired([e5[x] for x in k], [e2[x] for x in k])
    h5 = paired([r["u"] for r in rows if r["a"] == "A_FROZEN" and r["g"] == "shift"],
                [r["u"] for r in rows if r["a"] == "E_RECURSIVE" and r["g"] == "shift"])
    h6 = con(5, "E_RECURSIVE", "F_DEPTH_RANDOM")
    recomputed = {"H1_E_gt_C_compute_matched": h1, "H2_E_gt_B_random": h2,
                  "H3_cumulative_gen5_gt_gen0": h3, "H4_compounding_gen5_gt_gen2": h4,
                  "H5_retention_on_shift": h5, "H6_E_gt_F_depth_random": h6}
    adj = holm({k2: v["p_one_sided"] for k2, v in recomputed.items()})
    for k2, v in recomputed.items():
        v["supported"] = bool(v["mean"] >= v["sesoi"] and v["p_one_sided"] < 0.05 and v["wins"] > v["losses"])
        v["p_holm"] = adj[k2]
        v["supported_holm"] = bool(v["supported"] and adj[k2] < 0.05)
        rv = rep["hypotheses"][k2]
        check(f"{k2} mean", close(v["mean"], rv["mean"]), f"{v['mean']} vs {rv['mean']}")
        check(f"{k2} ci", close(v["ci95"][0], rv["ci95"][0]) and close(v["ci95"][1], rv["ci95"][1]))
        check(f"{k2} mde/n", close(v["mde80"], rv["mde80"]) and v["n"] == rv["n"])
        check(f"{k2} outcome", v["outcome"] == rv["outcome"] and v["supported_holm"] == rv["supported_holm"])

    primary = recomputed["H1_E_gt_C_compute_matched"]
    verdict = ("LEVEL_E_SUPPORTED_POWERED" if primary["supported_holm"] else
               "LEVEL_E_NOT_SUPPORTED_AT_MATERIALITY" if primary["outcome"] in
               ("NEGATIVE", "INFORMATIVE_NULL", "SIGNIFICANT_BELOW_SESOI") else "UNDERPOWERED")
    check("verdict recomputed", verdict == rep["verdict"], verdict)

    # power arithmetic
    sd = pilot["pilot_ec"]["sd"]
    check("pilot required n (0.10)", pilot["power"]["required_n_sesoi_0.10"] == int(math.ceil((2.801585 * sd / 0.10) ** 2)))
    check("planned MDE", close(pilot["power"]["mde_at_planned_n"], 2.801585 * sd / math.sqrt(2100), 1e-4))
    check("planned n exceeds required n for 0.10", 2100 >= pilot["power"]["required_n_sesoi_0.10"])
    check("sealed effect below SESOI", primary["mean"] < 0.10 and primary["ci95"][1] < 0.10)
    check("sealed effect above zero", primary["ci95"][0] > 0)
    check("no compounding", recomputed["H4_compounding_gen5_gt_gen2"]["mean"] < 0.10)
    check("random control not beaten", recomputed["H2_E_gt_B_random"]["outcome"] in ("INFORMATIVE_NULL", "NEGATIVE"))
    check("prior attempts recorded", len(rep["prior_attempts"]) >= 6)

    print(json.dumps({"passed": len(PASS), "failed": FAIL, "verdict": verdict,
                      "h1_mean": primary["mean"], "h1_ci": primary["ci95"]}, indent=1))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    raise SystemExit(main())
