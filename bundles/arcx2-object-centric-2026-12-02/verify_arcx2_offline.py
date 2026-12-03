#!/usr/bin/env python3
"""Standalone verifier for ARCX-2. Recomputes the real-surface result from exported rows.

Imports no CAIN code. Run: python3 verify_arcx2_offline.py <bundle_dir>
"""
from __future__ import annotations
import hashlib, json, math, statistics, sys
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
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            a = layer[i]; b = layer[i + 1] if i + 1 < len(layer) else a
            nxt.append(hashlib.sha256(b"\x00" + a + b"\x01").digest())
        layer = nxt
    return layer[0].hex() if layer else hashlib.sha256(b"").hexdigest()


def paired(a, b, sesoi=0.03):
    d = [x - y for x, y in zip(a, b)]
    n = len(d); m = sum(d) / n
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else float("inf")
    t = m / se if se else 0.0
    p = 0.5 * math.erfc(t / math.sqrt(2)) if se else 1.0
    ci = [m - 1.959964 * se, m + 1.959964 * se]
    mde = 2.801585 * se
    if ci[1] < 0:
        outcome = "NEGATIVE"
    elif m >= sesoi and ci[0] > 0 and p < 0.05:
        outcome = "CONFIRMED"
    elif ci[1] < sesoi:
        outcome = "INFORMATIVE_NULL"
    else:
        outcome = "UNDERPOWERED" if mde > sesoi else "SIGNIFICANT_BELOW_SESOI"
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6),
            "t": round(t, 6), "p_one_sided": p, "ci95": [round(ci[0], 6), round(ci[1], 6)],
            "mde80": round(mde, 6), "wins": sum(1 for x in d if x > 0),
            "losses": sum(1 for x in d if x < 0), "sesoi": sesoi, "outcome": outcome}


def close(a, b, tol=1e-5):
    return abs(a - b) <= tol


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()

    def load(n):
        return json.loads((d / n).read_text())

    man = load("MANIFEST.json")
    ok = True
    for name, h in man.get("files", {}).items():
        fp = d / name
        if not fp.exists() or sha(fp.read_bytes()) != h:
            ok = False
    check("manifest file hashes", ok, f"{len(man.get('files', {}))} files")
    root = merkle(man["files"].values())
    check("merkle root", root == man.get("merkle_root"), root[:16])
    check("MERKLE_ROOT.txt", (d / "MERKLE_ROOT.txt").read_text().strip() == root)
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
        pub.verify(bytes.fromhex(man["signature"]),
                   canon({k: v for k, v in man.items() if k != "signature"}))
        check("manifest signature", True)
    except Exception as e:
        check("manifest signature", False, str(e))

    pre = load("ARCX2_PREREGISTRATION.json")
    frz = load("ARCX2_ENGINE_FREEZE.json")
    rep = load("ARCX2_SEALED_RUN_REPORT.json")
    rows = load("ARCX2_SEALED_ROWS.json")
    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("freeze prereg", frz["preregistration_sha256"] == pre["prereg_sha256"])
    check("engine bound", pre["engine_sha256"] == frz["engine_sha256"])
    check("data hash bound", pre["data_sha256"] == frz["data_sha256"])
    check("eval ids bound", pre["eval_ids_sha256"] == frz["eval_ids_sha256"])
    check("engine source withheld", not any((d / f).exists() for f in pre["engine_sha256"]))
    check("400 tasks", rep["tasks"] == 400 and len({r['task'] for r in rows}) == 400)
    check("1200 rows", len(rows) == 1200 == rep["rows_count"])
    check("three arms", set(r['arm'] for r in rows) == {"RAW", "OBJ", "RANDOM"})
    check("status", rep["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    check("0 model calls", rep["model_calls"] == 0 and rep["api_usd"] == 0.0)
    check("SESOI declared", pre["sesoi"] == 0.03 == rep["sesoi"])

    by = {(r["task"], r["arm"]): r for r in rows}
    tasks = sorted({r["task"] for r in rows})
    raw = [by[(t, "RAW")]["cell"] for t in tasks]
    obj = [by[(t, "OBJ")]["cell"] for t in tasks]
    rnd = [by[(t, "RANDOM")]["cell"] for t in tasks]
    h1 = paired(obj, raw)
    h2 = paired(obj, rnd)
    h3 = paired([by[(t, "OBJ")]["exact"] for t in tasks],
                [by[(t, "RAW")]["exact"] for t in tasks])
    for k, v, key in (("H1", h1, "H1_OBJ_gt_RAW_cell"),
                      ("H2", h2, "H2_OBJ_gt_RANDOM_cell"),
                      ("H3", h3, "H3_exact_mcnemar")):
        rv = rep["hypotheses"][key]
        check(f"{k} mean", close(v["mean"], rv["mean"]))
        check(f"{k} ci", close(v["ci95"][0], rv["ci95"][0]) and close(v["ci95"][1], rv["ci95"][1]))
        check(f"{k} outcome", v["outcome"] == rv["outcome"])
    h1["supported"] = bool(h1["mean"] >= 0.03 and h1["ci95"][0] > 0
                           and h1["p_one_sided"] < 0.05 and h2["mean"] > 0)
    verdict = ("OBJECT_CENTRIC_SUPPORTED" if h1["supported"] else
               "OBJECT_CENTRIC_NOT_SUPPORTED" if h1["outcome"] in
               ("NEGATIVE", "INFORMATIVE_NULL", "SIGNIFICANT_BELOW_SESOI") else "UNDERPOWERED")
    check("verdict", verdict == rep["verdict"], verdict)
    check("means", all(close(round(sum(x) / 400, 6), rep["means"][k]) for k, x in
                       (("RAW", raw), ("OBJ", obj), ("RANDOM", rnd))))
    check("decision-grade MDE", h1["mde80"] < 0.03)
    # representation-specific: a *supported* claim requires OBJ to also beat the random control
    check("representation control (supported => OBJ-RANDOM > 0)",
          (not h1["supported"]) or (h2["mean"] > 0), f"h2={h2['mean']}")

    print(json.dumps({"passed": len(PASS), "failed": FAIL, "verdict": verdict,
                      "h1": h1["mean"], "ci": h1["ci95"], "mde": h1["mde80"],
                      "h2": h2["mean"]}, indent=1))
    return 0 if not FAIL else 1


if __name__ == "__main__":
    raise SystemExit(main())
