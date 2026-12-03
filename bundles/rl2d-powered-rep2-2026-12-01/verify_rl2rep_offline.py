#!/usr/bin/env python3
"""Standalone verifier for the RL-2D powered replication. Imports no CAIN code.

Recomputes every aggregate and every hypothesis from the exported worlds, checks the
signed manifest with Ed25519 and recomputes the Merkle root from the declared file hashes.

    python3 verify_rl2rep_offline.py <bundle-dir>
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

FAIL = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + str(detail)) if detail and not cond else ""))
    if not cond:
        FAIL.append(name)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(hashes):
    leaves = sorted(hashes)
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0] if leaves else sha(b"")


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n))


SESOI = 0.15


def stats(ws, a, b):
    d = [int(x[a]) - int(x[b]) for x in ws]
    n = len(d)
    m = sum(d) / n
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n)
    lo, hi = m - 1.96 * se, m + 1.96 * se
    mde = 2.802 * se
    ob = sum(1 for x in ws if x[a] and not x[b])
    oc = sum(1 for x in ws if x[b] and not x[a])
    p = mcnemar(ob, oc)
    outcome = ("CONFIRMED" if lo > 0 and m >= SESOI else
               "NEGATIVE" if hi < 0 and abs(m) >= SESOI else
               "UNDERPOWERED" if mde > SESOI else "INFORMATIVE_NULL")
    return {"n": n, "mean": m, "sd": sd, "ci95": [lo, hi], "mde80": mde, "sesoi": SESOI,
            "only_joint": ob, "only_old": oc, "mcnemar_p": p, "outcome": outcome}


def close(a, b, tol=1e-9):
    return abs(float(a) - float(b)) <= tol


def main():
    b = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    rep = json.loads((b / "RL2D_REP_REPORT.json").read_text())
    rows = json.loads((b / "RL2D_REP_ROWS.json").read_text())
    pre = json.loads((b / "RL2D_REP_PREREGISTRATION.json").read_text())
    man = json.loads((b / "MANIFEST.json").read_text())

    check("report is sealed", rep.get("sealed") is True)
    check("status line", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    check("zero model calls", rep.get("model_calls") == 0 and pre["cost"]["model_calls"] == 0)
    check("external review not claimed", rep.get("external_review") == "NOT_OBTAINED")

    # prereg integrity
    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])

    worlds = rows["worlds"]
    check("rows match design", len(worlds) == 2 * 3 * 96, len(worlds))

    fams = {}
    for fam in ("F1", "F2", "F3"):
        ws = [x for x in worlds if x["family"] == fam]
        fams[fam] = {
            "solved": {a: sum(1 for x in ws if x[a]) / len(ws) for a in
                       ("none", "old_solved", "old_wide_solved", "joint_solved", "random_solved", "oracle")},
            "joint_vs_old": stats(ws, "joint_solved", "old_solved"),
            "joint_vs_random": stats(ws, "joint_solved", "random_solved"),
            "joint_vs_old_wide": stats(ws, "joint_solved", "old_wide_solved"),
        }
    for fam in fams:
        for a in fams[fam]["solved"]:
            check(f"{fam} solved {a}", close(fams[fam]["solved"][a], rep["families"][fam]["solved"][a], 1e-9),
                  (fams[fam]["solved"][a], rep["families"][fam]["solved"][a]))
        for k in ("joint_vs_old", "joint_vs_random", "joint_vs_old_wide"):
            got, want = fams[fam][k], rep["families"][fam][k]
            check(f"{fam} {k} mean", close(got["mean"], want["mean"]))
            check(f"{fam} {k} outcome", got["outcome"] == want["outcome"], (got["outcome"], want["outcome"]))
            check(f"{fam} {k} mcnemar", close(got["mcnemar_p"], want["mcnemar_p"], 1e-9))

    s1 = stats([x for x in worlds if x["family"] == "F1" and x["salt"] == "rl2-rep-alpha"], "joint_solved", "old_solved")
    s2 = stats([x for x in worlds if x["family"] == "F1" and x["salt"] == "rl2-rep-beta"], "joint_solved", "old_solved")

    hy = rep["hypotheses"]
    expect = {
        "H1_F1_powered_confirmed": fams["F1"]["joint_vs_old"]["n"] >= 174 and fams["F1"]["joint_vs_old"]["outcome"] == "CONFIRMED",
        "H2_F1_beats_random": fams["F1"]["joint_vs_random"]["mean"] >= 0.30 and fams["F1"]["joint_vs_random"]["outcome"] == "CONFIRMED",
        "H3_heldout_F3": fams["F3"]["joint_vs_old"]["mean"] >= 0.15 and fams["F3"]["joint_vs_old"]["outcome"] == "CONFIRMED",
        "H4_heldout_F2_no_harm": (fams["F2"]["joint_vs_old"]["mean"] >= -0.05
                                  and fams["F2"]["solved"]["joint_solved"] >= 0.95
                                  and fams["F2"]["solved"]["old_solved"] >= 0.95),
        "H5_not_a_sample_budget_artifact": fams["F1"]["joint_vs_old_wide"]["mean"] >= 0.10,
        "H6_replication": s1["outcome"] == "CONFIRMED" and s2["outcome"] == "CONFIRMED",
    }
    for k, v in expect.items():
        check(f"{k} recomputed", hy[k]["supported"] == v, (hy[k]["supported"], v))
    ok = sum(1 for v in expect.values() if v)
    primary = all(expect.values())
    verdict = "RL2D_REPLICATED_POWERED" if primary else "NOT_SUPPORTED"
    check("hypothesis count", rep["hypotheses_supported"] == ok == 6, (rep["hypotheses_supported"], ok))
    check("verdict recomputed", rep["verdict"] == verdict, (rep["verdict"], verdict))
    check("primary flag", rep["primary_claim_supported"] == primary)

    # manifest / merkle / signature
    declared = man["files"]
    check("manifest engine_withheld", man.get("engine_withheld") is True)
    check("manifest external review", man.get("external_review") == "NOT_OBTAINED")
    check("manifest model calls", man.get("model_calls") == 0)
    actual = [p for p in b.rglob("*") if p.is_file() and p.name not in
              ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json")]
    check("every declared file present", sorted(str(p.relative_to(b)) for p in actual) == sorted(declared))
    recomputed = merkle([sha((b / rel).read_bytes()) for rel in declared])
    check("merkle root from declared hashes", recomputed == man["merkle_root"])
    check("merkle root file", (b / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    check("file hashes", all(sha((b / rel).read_bytes()) == h for rel, h in declared.items()))

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    body_man = {k: v for k, v in man.items() if k != "signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body_man))
        check("manifest signature", True)
    except Exception as e:  # noqa: BLE001
        check("manifest signature", False, e)

    print()
    if FAIL:
        print(f"FAILED {len(FAIL)} checks")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
