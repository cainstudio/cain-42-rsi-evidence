#!/usr/bin/env python3
"""RDE-1 standalone verifier (record-level; stdlib + cryptography only).

Recomputes every published mean, every paired contrast, the Holm correction,
the verdict and the oracle gap from the exported per-world rows, and checks the
preregistration, engine freeze, salt commitment, row binding, manifest
signature and Merkle root.

Usage: python3 verify_rde_offline.py [bundle_dir]
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SESOI = 0.10
ALPHA = 0.05
ARMS = ["G0_DECLARED", "G1_SYNTH", "G2_META", "G3_SECOND",
        "ABLATION", "RANDOM", "FROZEN"]


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(files):
    leaves = sorted(sha(p.read_bytes()) for p in files)
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0] if leaves else sha(b"")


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
    half = 1.96 * se
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6),
            "t": round(t, 6), "p_one_sided": p,
            "ci95": [round(m - half, 6), round(m + half, 6)],
            "mde80": round(2.802 * se, 6),
            "required_n": int(math.ceil((2.802 * sd / SESOI) ** 2)) if sd else 0,
            "wins": sum(1 for x in d if x > 0), "losses": sum(1 for x in d if x < 0)}


def holm(pvals):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    out, prev = {}, 0.0
    m = len(items)
    for i, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - i) * p))
        out[k] = adj
        prev = adj
    return out


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    checks, failures = [], []

    def check(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": str(detail)[:240]})
        if not ok:
            failures.append(name)

    rep = json.loads((root / "RDE_SEALED_RUN_REPORT.json").read_text())
    pre = json.loads((root / "RDE_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "RDE_ENGINE_FREEZE.json").read_text())
    sal = json.loads((root / "SALTS.revealed.json").read_text())
    com = json.loads((root / "SALTS.commitment.json").read_text())
    bind = json.loads((root / "RDE_ROWS_BINDING.json").read_text())
    rows = json.loads((root / "RDE_SEALED_ROWS.json").read_text())
    man = json.loads((root / "MANIFEST.json").read_text())
    n = json.loads((root / "SEALED_N.json").read_text())

    check("status line", rep.get("status_line") == STATUS)
    check("sealed mode", rep.get("mode") == "sealed")
    check("zero model calls", rep.get("model_calls") == 0 and man.get("model_calls") == 0)
    check("prereg hash", frz["preregistration_sha256"] == sha(json.dumps(pre, sort_keys=True).encode()))
    check("engine hashes", rep["engine_sha256"] == frz["engine_sha256"] == pre["engine_sha256"])
    check("salt commitment",
          sha(json.dumps(sal, sort_keys=True).encode()) == com["commitment_sha256"])
    check("row binding", sha(json.dumps(rows, sort_keys=True).encode()) == bind["rows_sha256"])
    check("row count", len(rows) == n["pairs_total"] == 160)
    check("salt count", len(sal["salts"]) == 2 and len({r["salt"] for r in rows}) == 2)
    check("worlds per salt", all(sum(1 for r in rows if r["salt"] == s) == 80 for s in sal["salts"]))
    check("meta budget", rep["budget"]["meta_evaluations_per_arm"] == 256)
    check("campaign budget", rep["budget"]["campaign_evaluations"] == 480)
    check("arms present", all(a in rows[0] for a in ARMS + ["ORACLE"]))

    # recompute per-world and aggregate means
    per = {a: [mean(r[a]["sealed"]) for r in rows] for a in ARMS}
    per_oracle = [mean(r["ORACLE"]["sealed"]) for r in rows]
    means = {a: round(mean(per[a]), 6) for a in ARMS}
    check("means recompute", means == rep["means"], means)
    oracle_mean = round(mean(per_oracle), 6)
    check("oracle recomputes", oracle_mean == rep["oracle_mean"])
    check("oracle gap", abs(round(oracle_mean - means["G2_META"], 6) - rep["oracle_gap"]) <= 1e-6)

    h = {
        "H1_G1_gt_G0": paired(per["G1_SYNTH"], per["G0_DECLARED"]),
        "H2_G2_gt_G1": paired(per["G2_META"], per["G1_SYNTH"]),
        "H3_G2_gt_RANDOM": paired(per["G2_META"], per["RANDOM"]),
        "H4_G1_gt_ABLATION": paired(per["G1_SYNTH"], per["ABLATION"]),
        "H5_G3_gt_G1": paired(per["G3_SECOND"], per["G1_SYNTH"]),
        "H6_G2_gt_G0": paired(per["G2_META"], per["G0_DECLARED"]),
        "H8_G1_gt_FROZEN": paired(per["G1_SYNTH"], per["FROZEN"]),
    }
    pv = {k: v["p_one_sided"] for k, v in h.items()}
    hv = holm(pv)
    for k, v in h.items():
        v["p_holm"] = hv[k]
        v["supported"] = (v["mean"] >= SESOI) and (hv[k] < ALPHA)
        v["supported_holm"] = v["supported"]
    shift_g2 = [mean(r["G2_META"]["shift"]) for r in rows]
    shift_g0 = [mean(r["G0_DECLARED"]["shift"]) for r in rows]
    d = [a - b for a, b in zip(shift_g2, shift_g0)]
    h["H7_no_negative_transfer"] = {
        "n": len(d), "mean": round(mean(d), 6),
        "sd": round(statistics.stdev(d) if len(d) > 1 else 0.0, 6),
        "wins": sum(1 for x in d if x > 0), "losses": sum(1 for x in d if x < 0),
        "supported": mean(d) >= -0.05,
    }
    for k, v in h.items():
        rv = rep["hypotheses"][k]
        for field in ("mean", "sd", "n"):
            check(f"{k}.{field}", abs(v[field] - rv[field]) <= 1e-6)
        if "p_holm" in v:
            check(f"{k}.p_holm", abs(v["p_holm"] - rv["p_holm"]) <= 1e-9)
        check(f"{k}.supported", v["supported"] == rv["supported"])

    h1 = h["H1_G1_gt_G0"]["supported"]
    h2 = h["H2_G2_gt_G1"]["supported"]
    h3 = h["H3_G2_gt_RANDOM"]["supported"]
    h4 = h["H4_G1_gt_ABLATION"]["supported"]
    verdict = ("SUPPORTED" if (h1 and h2 and h3 and h4)
               else ("PARTIAL" if h1 else "NOT_SUPPORTED"))
    check("verdict recomputes", verdict == rep["verdict"], verdict)
    check("verdict rule stated", "H1 and H2 and H3 and H4" in pre["verdict_rule"]["SUPPORTED"])

    # manifest
    body = {k: v for k, v in man.items() if k != "signature"}
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon(body))
        sig_ok = True
    except Exception:
        sig_ok = False
    check("manifest signature", sig_ok)
    files = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                      "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    check("manifest file set", set(man["files"]) == {str(p.relative_to(root)) for p in files})
    check("file hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(root))]
                             for p in files))
    check("merkle root", merkle(files) == man["merkle_root"]
          == (root / "MERKLE_ROOT.txt").read_text().strip())
    check("engine withheld", man.get("engine_withheld") is True)
    check("external review not claimed", man.get("external_review") == "NOT_OBTAINED")

    out = {"checks": len(checks), "passed": sum(c["ok"] for c in checks),
           "failed": failures, "verdict": rep["verdict"],
           "all_ok": not failures, "checks_detail": checks}
    print(json.dumps(out, indent=1))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
