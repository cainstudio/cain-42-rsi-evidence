#!/usr/bin/env python3
"""Standalone verifier for B1-R2 (independent implementation). Stdlib + cryptography only."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except Exception:  # pragma: no cover
    Ed25519PublicKey = None

F = []


def ck(ok, why):
    if not ok:
        F.append(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def main(d):
    d = Path(d)
    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k not in ("signature", "signed_at")}
    ck(man.get("schema") == "cain42.b1r2.manifest.v1", "manifest schema")
    if Ed25519PublicKey is not None and man.get("public_key"):
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
                bytes.fromhex(man["signature"]), canon(body))
        except Exception as e:  # noqa: BLE001
            F.append(f"manifest signature: {e}")
    fs = man.get("files") or {}
    for name, h in fs.items():
        p = d / name
        ck(p.is_file() and sha(p.read_bytes()) == h, f"file {name}")
    ck((d / "MERKLE_ROOT.txt").read_text().strip() == sha("".join(sorted(fs.values())).encode()), "merkle root")

    rows = json.loads((d / "B1R2_ROWS.json").read_text())
    rep = json.loads((d / "B1R2_RESULT.json").read_text())
    pre = json.loads((d / "B1R2_PREREGISTRATION.json").read_text())
    ck(rep["rows_sha256"] == sha((d / "B1R2_ROWS.json").read_bytes()), "rows sha")
    ck(rep["prereg_sha256"] == sha((d / "B1R2_PREREGISTRATION.json").read_bytes()), "prereg sha")
    ck(pre["design"]["sesoi"] == 0.05, "sesoi")
    ck(len(rows) == 16, "16 campaigns")

    dlt = [r["P1"] - r["P0"] for r in rows]
    n = len(dlt); m = statistics.fmean(dlt); sd = statistics.stdev(dlt)
    mde = 2.802 * sd / math.sqrt(n)
    v = ("UNDERPOWERED" if mde >= 0.05 else "CONFIRMED" if m >= 0.05 and m >= mde
         else "NEGATIVE" if m <= -0.05 and abs(m) >= mde else "INFORMATIVE_NULL")
    ck(abs(rep["effect"] - m) < 1e-6, "effect")
    ck(abs(rep["mde"] - mde) < 1e-6, "mde")
    ck(rep["verdict"] == v, f"verdict {rep['verdict']} != {v}")
    ck(v == "INFORMATIVE_NULL" and rep["same_class"], "replication class")
    ck(abs(rep["controls"]["P1_minus_R"] - statistics.fmean(r["P1"] - r["R"] for r in rows)) < 1e-6, "P1-R")
    ck(abs(rep["controls"]["P1_minus_X2"] - statistics.fmean(r["P1"] - r["X2"] for r in rows)) < 1e-6, "P1-X2")
    for k in ("P0", "P1", "R", "X2"):
        ck(abs(rep["means"][k] - statistics.fmean(r[k] for r in rows)) < 1e-6, f"mean {k}")

    if F:
        print("B1R2 FAIL")
        for x in F:
            print(" -", x)
        return 1
    print(f"B1R2 OK · {v} · n={n} · effect {m:+.6f} · MDE {mde:.6f} · P1-X2 {rep['controls']['P1_minus_X2']:+.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
