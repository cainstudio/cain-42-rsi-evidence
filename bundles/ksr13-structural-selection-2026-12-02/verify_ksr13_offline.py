#!/usr/bin/env python3
"""Standalone verifier for KSR-13. Imports no CAIN code.

Recomputes every paired contrast, every hypothesis and the verdict from the
exported per-task vectors in KSR13_REPORT.json, then verifies the manifest
hashes, Merkle root and Ed25519 signature. It does not re-execute the engine
(engine source is withheld); a re-signed vector edit is caught here.
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SESOI = 0.05


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(hs):
    layer = sorted(hs)
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [sha((layer[i] + layer[i + 1]).encode()) for i in range(0, len(layer), 2)]
    return layer[0] if layer else sha(b"")


def paired(a, b):
    n = len(a)
    d = [x - y for x, y in zip(a, b)]
    m = sum(d) / n
    var = sum((x - m) ** 2 for x in d) / (n - 1)
    se = math.sqrt(var / n)
    t = m / se if se else 0.0
    p = math.erfc(abs(t) / math.sqrt(2))
    ci = (m - 1.96 * se, m + 1.96 * se)
    return {"n": n, "mean_diff": round(m, 6), "sd": round(math.sqrt(var), 6), "se": round(se, 6),
            "t": round(t, 4), "p_two_sided": p, "ci95": [round(ci[0], 6), round(ci[1], 6)],
            "mde80": round(2.802 * se, 6) if se else 0.0,
            "wins": sum(1 for x in d if x > 0), "losses": sum(1 for x in d if x < 0),
            "ties": sum(1 for x in d if x == 0),
            "classification": ("CONFIRMED" if ci[0] > 0 and m >= SESOI else
                               "SIGNIFICANT_BELOW_SESOI" if ci[0] > 0 else
                               "NEGATIVE" if ci[1] < 0 else "INCONCLUSIVE")}


def check(bundle: Path):
    errs, checks = [], 0
    man = json.loads((bundle / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature_hex"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key_hex"])).verify(
            bytes.fromhex(man["signature_hex"]), json.dumps(body, sort_keys=True, separators=(",", ":")).encode())
        checks += 1
    except Exception as e:  # noqa: BLE001
        errs.append(f"signature {e}")
    for name, h in man["files"].items():
        p = bundle / name
        if not p.exists() or sha(p.read_bytes()) != h:
            errs.append(f"hash {name}")
    checks += 1
    if merkle(list(man["files"].values())) != man["merkle_root"]:
        errs.append("merkle")
    checks += 1
    if man.get("external_reproductions") != 0 or "AGI: NOT ESTABLISHED" not in man.get("status_line", ""):
        errs.append("status/er")
    rep = json.loads((bundle / "KSR13_REPORT.json").read_text())
    runs = rep["runs"]
    if len(runs) != 6:
        errs.append("expected 6 regime-salt runs")
    rec = {}
    for L in (3, 4, 5):
        rs = [r for r in runs if r["L"] == L]
        for target in ("HUMAN", "RESTART", "DOUBLE"):
            rec[f"L{L}:MINED_vs_{target}"] = [paired(r["vectors"]["MINED"], r["vectors"][target]) for r in rs]
    for k, rows in rec.items():
        for i, c in enumerate(rows):
            stored = rep["contrasts"][k][i]
            for f in ("mean_diff", "sd", "se", "t", "ci95", "mde80", "wins", "losses", "ties", "classification"):
                if stored[f] != c[f]:
                    errs.append(f"{k}[{i}].{f}")
    checks += 1
    # hypotheses + verdict
    for target in ("HUMAN", "RESTART", "DOUBLE"):
        rows = [c for L in (3, 4, 5) for c in rec[f"L{L}:MINED_vs_{target}"]]
        exp = all(c["classification"] == "CONFIRMED" for c in rows)
        if rep["hypotheses"][f"H_MINED_gt_{target}"]["supported"] != exp:
            errs.append(f"H_MINED_gt_{target}")
    # pooled rates and the finding sentence are derived, so recompute them
    for L in (3, 4, 5):
        rs = [r for r in runs if r["L"] == L]
        for a in ("FROZEN", "HUMAN", "MINED", "RESTART", "DOUBLE"):
            exp = round(sum(r["rates"][a] for r in rs) / len(rs), 4)
            if rep["pooled_rates"][f"L{L}"][a] != exp:
                errs.append(f"pooled L{L} {a}")
    diffs = {L: round(sum(c["mean_diff"] for c in rec[f"L{L}:MINED_vs_RESTART"]) / 2, 4) for L in (3, 4, 5)}
    exp_finding = (f"MINED vs RESTART mean difference by regime: L3 {diffs[3]:+.4f}, "
                   f"L4 {diffs[4]:+.4f}, L5 {diffs[5]:+.4f}.")
    if rep.get("finding") != exp_finding:
        errs.append("finding")
    checks += 1
    exp_verdict = "SUPPORTED" if all(rep["hypotheses"][f"H_MINED_gt_{t}"]["supported"]
                                     for t in ("HUMAN", "RESTART", "DOUBLE")) else "NOT_SUPPORTED"
    if rep["verdict"] != exp_verdict:
        errs.append("verdict")
    checks += 1
    return errs, checks


def tamper(bundle: Path) -> int:
    cases = [
        ("flip_verdict", lambda d: d.__setitem__("verdict", "SUPPORTED")),
        ("flip_hypothesis", lambda d: d["hypotheses"]["H_MINED_gt_RESTART"].__setitem__("supported", True)),
        ("flip_a_vector", lambda d: d["runs"][0]["vectors"]["MINED"].__setitem__(0, 1 - d["runs"][0]["vectors"]["MINED"][0])),
        ("flip_a_rate", lambda d: d["pooled_rates"]["L3"].__setitem__("MINED", 0.99)),
        ("flip_a_contrast", lambda d: d["contrasts"]["L3:MINED_vs_RESTART"][0].__setitem__("mean_diff", 0.3)),
        ("drop_a_run", lambda d: d["runs"].pop()),
        ("rewrite_finding", lambda d: d.__setitem__("finding", "mining dominates")),
    ]
    rejected, rows = 0, []
    from cryptography.hazmat.primitives import serialization
    key = serialization.load_pem_private_key((bundle.parent / "keys" / "ksr13.pem").read_bytes(), None)
    for name, fn in cases:
        tmp = Path(tempfile.mkdtemp())
        try:
            for p in bundle.rglob("*"):
                if p.is_file():
                    q = tmp / p.relative_to(bundle); q.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, q)
            d = json.loads((tmp / "KSR13_REPORT.json").read_text()); fn(d)
            (tmp / "KSR13_REPORT.json").write_text(json.dumps(d, indent=2))
            man = json.loads((tmp / "MANIFEST.json").read_text())
            man["files"]["KSR13_REPORT.json"] = sha((tmp / "KSR13_REPORT.json").read_bytes())
            man["merkle_root"] = merkle(list(man["files"].values()))
            body = {k: v for k, v in man.items() if k != "signature_hex"}
            man["signature_hex"] = key.sign(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hex()
            (tmp / "MANIFEST.json").write_text(json.dumps(man, indent=2))
            errs, _ = check(tmp)
            ok = bool(errs); rejected += ok
            rows.append({"mutation": name, "rejected": ok, "reason": errs[0] if errs else "NOT CAUGHT"})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    out = {"schema": "cain42.ksr13.tamper.v1", "total": len(cases), "rejected": rejected,
           "all_rejected": rejected == len(cases), "rows": rows}
    print(json.dumps(out, indent=1))
    return 0 if out["all_rejected"] else 1


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit("usage: verify_ksr13_offline.py <bundle> [--tamper]")
    b = Path(args[0])
    if "--tamper" in sys.argv:
        return tamper(b)
    errs, checks = check(b)
    print(json.dumps({"schema": "cain42.ksr13.verification.v1", "passed": not errs,
                      "checks": checks, "errors": errs}, indent=1))
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
