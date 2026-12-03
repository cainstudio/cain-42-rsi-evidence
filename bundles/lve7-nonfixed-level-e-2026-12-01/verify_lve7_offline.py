#!/usr/bin/env python3
"""Standalone verifier for the LVE-7 bundle. Imports no CAIN code."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SESOI = 0.10
ARMS = ("A", "B", "C", "D", "E", "F", "G", "H")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(fs):
    l = sorted(sha(p.read_bytes()) for p in fs)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def paired(rows, a, b):
    ma = {(r["salt"], r["lineage"]): r["held"]["solved"] for r in rows if r["arm"] == a}
    mb = {(r["salt"], r["lineage"]): r["held"]["solved"] for r in rows if r["arm"] == b}
    ds = [ma[k] - mb[k] for k in ma if k in mb]
    m = statistics.fmean(ds)
    sd = statistics.stdev(ds) if len(ds) > 1 else 0.0
    mde = 2.802 * sd / math.sqrt(len(ds)) if len(ds) > 1 else 0.0
    return {"n": len(ds), "mean": round(m, 6), "mde": round(mde, 6),
            "wins": sum(1 for d in ds if d > 0)}


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    man = json.loads((root / "MANIFEST.json").read_text())
    rep = json.loads((root / "LVE7_RUN_REPORT.json").read_text())
    checks = []

    def ck(n, ok, d=""):
        checks.append({"check": n, "ok": bool(ok), "detail": d})

    files = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json"))
    ck("manifest.files_match", {str(p.relative_to(root)): sha(p.read_bytes()) for p in files} == man["files"])
    ck("manifest.merkle", merkle(files) == man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        body = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("manifest.signature", True)
    except Exception as e:  # noqa: BLE001
        ck("manifest.signature", False, str(e)[:200])
    ck("report.status_line", rep.get("status_line") == STATUS)
    ck("report.model_calls_zero", rep.get("model_calls") == 0)
    rows = rep["rows"]
    ck("rows.count", len(rows) == 2 * 24 * len(ARMS), str(len(rows)))

    ga = paired(rows, "G", "A")
    gh = paired(rows, "G", "H")
    ca = paired(rows, "C", "A")
    ba = paired(rows, "B", "A")
    ck("G-A.recomputed", abs(ga["mean"] - rep["paired"]["G-A"]["mean"]) <= 1e-6 and ga["n"] == rep["paired"]["G-A"]["n"])
    ck("G-H.recomputed", abs(gh["mean"] - rep["paired"]["G-H"]["mean"]) <= 1e-6)
    ck("C-A.recomputed", abs(ca["mean"] - rep["paired"]["C-A"]["mean"]) <= 1e-6)
    H = rep["hypotheses"]
    ck("H1.matches", (ga["mean"] >= SESOI and ga["mde"] < SESOI) == H["H1_G_beats_A"]["supported"])
    ck("H3.matches", (gh["mean"] >= SESOI and gh["mde"] < SESOI) == H["H3_G_beats_H"]["supported"])
    ck("H4.matches", (ga["mean"] > ca["mean"]) == H["H4_beats_stronger"]["supported"])
    ck("H5.matches", (ga["mean"] > ba["mean"]) == H["H5_beats_random"]["supported"])
    ck("verdict", (rep["verdict"] == "LEVEL_E_NONFIXED_SUPPORTED") == all(v["supported"] for v in H.values()))
    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "checks_passed": sum(1 for c in checks if c["ok"]),
                      "checks_total": len(checks), "checks": checks}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
