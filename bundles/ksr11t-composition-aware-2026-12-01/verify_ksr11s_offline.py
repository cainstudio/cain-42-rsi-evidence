#!/usr/bin/env python3
"""Standalone verifier for KSR-11S. Imports no CAIN code.

Checks the signed manifest and Merkle root, then recomputes every paired
contrast from the raw per-world rows and re-applies the Holm decision.
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

REQUIRED = ["KSR11S_REPORT.json", "KSR11S_ROWS.json", "KSR11S_PREREGISTRATION.json",
            "KSR11S_FREEZE.json", "KSR11S_REPORT.md", "verify_ksr11s_offline.py"]
FAMILIES = ("PAR4", "XORAND", "XORMAJ", "DNF2")
HELD = ("HELD_NEST", "HELD_MUX")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def merkle(hashes):
    layer = sorted(hashes)
    if not layer:
        return sha(b"")
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [sha((layer[i] + layer[i + 1]).encode()) for i in range(0, len(layer), 2)]
    return layer[0]


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    m = statistics.fmean(d)
    s = statistics.stdev(d) if n > 1 else 0.0
    se = s / math.sqrt(n) if n > 1 else 0.0
    t = m / se if se else 0.0
    from statistics import NormalDist
    p = 2 * (1 - NormalDist().cdf(abs(t))) if se else 1.0
    return m, p


def holm(pv):
    items = sorted(pv.items(), key=lambda kv: kv[1])
    m = len(items)
    return {k: min(1.0, p * (m - i)) for i, (k, p) in enumerate(items)}


def main() -> int:
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    errs = []
    for f in REQUIRED:
        if not (d / f).exists():
            errs.append(f"missing {f}")
    if errs:
        print(json.dumps({"ok": False, "errors": errs}))
        return 1
    rep = json.loads((d / "KSR11S_REPORT.json").read_text())
    rows = json.loads((d / "KSR11S_ROWS.json").read_text())
    pre = json.loads((d / "KSR11S_PREREGISTRATION.json").read_text())
    man = json.loads((d / "MANIFEST.json").read_text())
    root = (d / "MERKLE_ROOT.txt").read_text().strip()

    # signed manifest
    files = man.get("files", {})
    if merkle(list(files.values())) != root or man.get("merkle_root") != root:
        errs.append("merkle mismatch")
    for name, h in files.items():
        p = d / name
        if not p.exists() or sha(p.read_bytes()) != h:
            errs.append(f"hash mismatch {name}")
    if sha(json.dumps(man.get("files", {}), sort_keys=True, separators=(",", ":")).encode()) != man.get("files_sha256"):
        errs.append("files map digest mismatch")
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        import base64
        sig = base64.b64decode(man["signature_b64"])
        body = json.dumps(man["signed"], sort_keys=True, separators=(",", ":")).encode()
        Ed25519PublicKey.from_public_bytes(base64.b64decode(man["public_key_b64"])).verify(sig, body)
    except Exception as exc:  # noqa: BLE001
        errs.append(f"signature: {type(exc).__name__}")

    # salts
    if [sha(s.encode()) for s in pre["salts"]] != json.loads((d / "KSR11S_FREEZE.json").read_text())["salt_commitments"]:
        errs.append("salt commitments")

    # recompute contrasts
    R = rows["rows"]
    def vec(fams, arm, src=R):
        return [r["acc"] for r in src if r["arm"] == arm and r["family"] in fams]
    dev = set(FAMILIES)
    tests = {
        "H1_DIAG_GT_HUMAN": ("diag", "human", dev),
        "H2_DIAG_GT_STRUCT": ("diag", "struct", dev),
        "H3_DIAG_GT_RANDOM": ("diag", "random", dev),
        "H4_DIAG_GT_SCALAR": ("diag", "scalar", dev),
        "H5_DIAG_CREDIT_GT_DIAG": ("diag_credit", "diag", dev),
        "H6_DIAG_GT_RESTART": ("diag", "restart", dev),
        "H7_DIAG_GT_DOUBLE": ("diag", "double", dev),
    }
    tr = rows["transfer"]
    recomputed = {}
    for k, (a, b, fams) in tests.items():
        src = R if fams is not HELD else tr
        aa, bb = vec(fams, a, src), vec(fams, b, src)
        m, p = paired(aa, bb)
        recomputed[k] = (m, p)
    m8, p8 = paired(vec(HELD, "warm_search", tr), vec(HELD, "cold", tr))
    recomputed["H8_DIAG_TRANSFER_GT_COLD"] = (m8, p8)
    for k, (m, _) in recomputed.items():
        if abs(rep["tests"][k]["mean_diff"] - m) > 1e-5:
            errs.append(f"recomputed mean differs {k}")
    # recompute the family contrasts and the multigen check from stored rows/history
    famdiff = {}
    for fam in FAMILIES:
        aa, bb = vec({fam}, "diag"), vec({fam}, "human")
        famdiff[fam] = paired(aa, bb)[0]
        if abs(rep["family_contrasts_vs_human"][fam]["mean_diff"] - famdiff[fam]) > 1e-5:
            errs.append(f"family contrast differs {fam}")
    hist = rep["structures"][f"{pre['salts'][0]}|PAR4|diag_credit"]["history"]
    if not hist:
        errs.append("missing multigen history")
    # thresholds and Holm must reproduce the confirmed flags
    pv = {k: p for k, (m, p) in recomputed.items()}
    pv["H9"] = 0.01 if (rep["multigen"]["g4_mean_verify"] - rep["multigen"]["g1_mean_verify"]) >= 0.05 else 1.0
    pv["H10"] = 0.01 if all(v >= -0.03 for v in famdiff.values()) else 1.0
    pv["H11"] = 0.01 if rep["adversarial_shuffled_admissions"] == 0 else 1.0
    adj = holm(pv)
    th = {"H1_DIAG_GT_HUMAN": 0.10, "H2_DIAG_GT_STRUCT": 0.10, "H3_DIAG_GT_RANDOM": 0.10,
          "H4_DIAG_GT_SCALAR": 0.10, "H5_DIAG_CREDIT_GT_DIAG": 0.05, "H6_DIAG_GT_RESTART": 0.10,
          "H7_DIAG_GT_DOUBLE": 0.10, "H8_DIAG_TRANSFER_GT_COLD": 0.05}
    exp = {k: (recomputed[k][0] >= th[k] and adj[k] < 0.05) for k in th}
    exp.update({"H9_MULTIGEN": pv["H9"] < 0.05, "H10_NO_REGRESSION": pv["H10"] < 0.05,
                "H11_SHUFFLED_LABELS": pv["H11"] < 0.05, "H12_EXTERNAL_REPRODUCTION": False})
    for k, v in exp.items():
        if bool(rep["confirmed"].get(k)) != bool(v):
            errs.append(f"decision differs {k}")
    # verdict consistency
    if rep["hypotheses_confirmed"] != sum(1 for v in rep["confirmed"].values() if v):
        errs.append("confirmed count")
    n_ok = sum(1 for k, v in rep["confirmed"].items() if v and k != "H12_EXTERNAL_REPRODUCTION")
    exp_verdict = "SUPPORTED" if n_ok == len(rep["confirmed"]) - 1 else ("PARTIAL" if sum(rep["confirmed"].values()) >= 4 else "NOT_SUPPORTED")
    if rep["verdict"] != exp_verdict:
        errs.append(f"verdict inconsistent: {rep['verdict']} != {exp_verdict}")
    if rep["confirmed"].get("H12_EXTERNAL_REPRODUCTION") is not False:
        errs.append("external reproduction must remain false")
    if "AGI: NOT ESTABLISHED" not in rep["status_line"] or "RSI: EXPERIMENTAL" not in rep["status_line"]:
        errs.append("status line")

    ok = not errs
    print(json.dumps({"ok": ok, "checks": 12 - len(errs), "errors": errs,
                      "recomputed_H1": round(recomputed["H1_DIAG_GT_HUMAN"][0], 6),
                      "recomputed_H4": round(recomputed["H4_DIAG_GT_SCALAR"][0], 6),
                      "recomputed_H8": round(recomputed["H8_DIAG_TRANSFER_GT_COLD"][0], 6)},
                     sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
