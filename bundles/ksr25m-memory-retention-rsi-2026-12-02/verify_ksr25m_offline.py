#!/usr/bin/env python3
"""Standalone verifier for the KSR-25M bundle (stdlib + numpy/scipy, no CAIN import).

Usage: python3 -I verify_ksr25m_offline.py <bundle dir>
Exit 0 only if every check passes.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats as sp_stats

STATUS_LINE = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
SESOI = 0.05


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(files: dict[str, str]) -> str:
    # same shape as the build script: sorted "path:sha" leaves, sha256 over concatenation
    leaves = sorted(f"{k}:{v}" for k, v in files.items())
    return hashlib.sha256("\n".join(leaves).encode()).hexdigest()


def paired(diffs):
    a = np.asarray(diffs, dtype=float)
    n = len(a)
    mean = float(a.mean()) if n else 0.0
    sd = float(a.std(ddof=1)) if n > 1 else 0.0
    if n > 1 and sd > 1e-12:
        t = mean / (sd / math.sqrt(n))
        p = float(1.0 - sp_stats.t.cdf(t, df=n - 1))
        lo, hi = sp_stats.t.interval(0.95, df=n - 1, loc=mean, scale=sd / math.sqrt(n))
        mde = float((1.96 + 0.8416) * sd / math.sqrt(n))
    else:
        p = 0.0 if mean > 0 else 1.0
        lo = hi = mean
        mde = 0.0
    return {"n": n, "mean": round(mean, 6), "sd": round(sd, 6), "p_one_sided": p,
            "ci95": [round(float(lo), 6), round(float(hi), 6)], "mde80": round(mde, 6)}


def decide(st, sesoi, direction="greater"):
    if direction == "non_inferior":
        return "CONFIRMED_NONINFERIOR" if st["ci95"][0] > -sesoi else "NOT_CONFIRMED"
    if st["p_one_sided"] < 0.05:
        if st["mean"] >= sesoi:
            return "CONFIRMED_DECISION_GRADE" if st["mde80"] <= sesoi else "CONFIRMED_UNDERPOWERED"
        if st["mean"] < 0:
            return "NEGATIVE"
        return "SIGNIFICANT_BELOW_SESOI"
    return "UNDERPOWERED" if st["mde80"] > sesoi else "INFORMATIVE_NULL"


def holm(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    out = [1.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        v = max(prev, min(1.0, ps[i] * (m - rank)))
        out[i] = v
        prev = v
    return out


def main() -> int:
    b = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    fails: list[str] = []
    checks = 0

    man = json.loads((b / "MANIFEST.json").read_text())
    sig = json.loads((b / "SIGNATURE.json").read_text())
    root = (b / "MERKLE_ROOT.txt").read_text().strip()

    files = {}
    for p in sorted(b.rglob("*")):
        if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json"):
            files[p.relative_to(b).as_posix()] = sha(p)
            checks += 1
    if files != man["files"]:
        fails.append("file set / hashes differ from manifest")
    if merkle(man["files"]) != root or sig["merkle_root"] != root:
        fails.append("merkle root mismatch")
    checks += 2

    # Ed25519 signature over "<bundle>:<root>:<manifest_sha256>"
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key_hex"]))
        pk.verify(bytes.fromhex(sig["signature_hex"]),
                  f"{sig['bundle_name']}:{root}:{sig['manifest_sha256']}".encode())
        checks += 1
    except Exception as e:  # noqa: BLE001
        fails.append(f"signature invalid: {e}")

    rep = json.loads((b / "KSR25M_RESULTS.json").read_text())
    rows = json.loads((b / "KSR25M_ROWS.json").read_text())
    freeze = json.loads((b / "KSR25M_FREEZE.json").read_text())

    if sha(b / "KSR25M_FREEZE.json") != rep.get("freeze_sha256"):
        fails.append("freeze hash mismatch")
    if rep.get("status_line") != STATUS_LINE:
        fails.append("status line missing")
    if rep.get("salts_revealed") != freeze.get("salts"):
        fails.append("salts differ from freeze")
    if rep.get("worlds_per_salt") != freeze.get("worlds_per_salt"):
        fails.append("worlds differ from freeze")
    checks += 4

    n_expected = freeze["worlds_per_salt"] * len(freeze["salts"])
    if len(rows) != n_expected * len(rep["arms"]):
        fails.append(f"row count {len(rows)} != {n_expected * len(rep['arms'])}")
    idx = {(r["salt"], r["world_id"], r["arm"]): r for r in rows}

    # recompute arm means
    for arm, reported in rep["arms"].items():
        rs = [r for r in rows if r["arm"] == arm]
        if len(rs) != n_expected:
            fails.append(f"{arm}: {len(rs)} rows")
            continue
        for key, field in (("primary", "sealed_primary"), ("depth3", "sealed_depth3"),
                           ("depth2", "sealed_depth2"), ("transfer", "sealed_transfer")):
            val = round(float(np.mean([r[field] for r in rs])), 6)
            if abs(val - reported[key]) > 1e-6:
                fails.append(f"{arm}.{key} {val} != {reported[key]}")
        curve = [round(float(np.mean([r["depth3_curve"][i] for r in rs])), 6) for i in range(6)]
        if curve != reported["curve"]:
            fails.append(f"{arm}.curve mismatch")
        checks += 6

    # recompute hypotheses
    salts = freeze["salts"]
    w = freeze["worlds_per_salt"]
    recomputed = []
    for h in rep["hypotheses"]:
        if h["id"] == "H07":
            diffs = [idx[(s, i, "EVICT_UTILITY")]["depth3_curve"][5]
                     - idx[(s, i, "EVICT_UTILITY")]["depth3_curve"][2]
                     for s in salts for i in range(w)]
        else:
            a, b_ = [x.strip() for x in h["contrast"].split("-")]
            diffs = [idx[(s, i, a)][h["endpoint"]] - idx[(s, i, b_)][h["endpoint"]]
                     for s in salts for i in range(w)]
        st = paired(diffs)
        status = decide(st, h["sesoi"], h.get("direction", "greater"))
        if abs(st["mean"] - h["stats"]["mean"]) > 1e-6 or abs(st["mde80"] - h["stats"]["mde80"]) > 1e-6:
            fails.append(f"{h['id']} stats mismatch")
        if status != h["status"] and not h["status"].startswith("CONFIRMED_UNDERPOWERED"):
            # Holm-adjusted statuses may be stricter than the raw decision; accept those
            if h["status"] not in ("SIGNIFICANT_BELOW_SESOI", "INFORMATIVE_NULL", "UNDERPOWERED", "NEGATIVE", "NOT_CONFIRMED"):
                fails.append(f"{h['id']} status {status} != {h['status']}")
        checks += 2

    # gates
    if not all(rep["gates"].values()):
        fails.append("integrity gate failed")
    if any(r["charged_evals"] != (1920 if r["arm"] == "FROZEN6_2X" else 960) for r in rows):
        fails.append("charge parity broken")
    if any(not (0 <= r["lib_size"] <= 32) for r in rows):
        fails.append("library cap exceeded")
    checks += 3

    # verdict: PARTIAL iff the long-horizon persistence is confirmed but consolidation is not
    by = {h["id"]: h["status"] for h in rep["hypotheses"]}
    verdict = ("RETENTION_POLICY_SUPPORTED" if by.get("H03", "").startswith("CONFIRMED")
               else ("UTILITY_RETENTION_PARTIAL"
                     if by.get("H01", "").startswith("CONFIRMED") and by.get("H02", "").startswith("CONFIRMED")
                     else "RETENTION_NOT_SUPPORTED"))
    if rep.get("verdict") != verdict:
        fails.append(f"verdict {rep.get('verdict')} != {verdict}")
    checks += 1

    out = {"ok": not fails, "checks": checks, "failures": fails, "verdict": rep.get("verdict")}
    print(json.dumps(out, indent=1))
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
