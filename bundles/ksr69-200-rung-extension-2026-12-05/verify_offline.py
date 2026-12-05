#!/usr/bin/env python3
"""KSR-69 offline verifier. Standard library only. No network.

Checks the KSR-68 audit, the 200-slot registry, rung 101, the second-order
conclusion, external-reproduction count, and the manifest + Merkle root.
Exits 0 only if every check passes.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAILS, CHECKS = [], 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)
    else:
        print("ok:", msg)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(leaves):
    level = list(leaves)
    tree = [level]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            nxt.append(level[i] if i + 1 == len(level)
                       else hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest())
        tree.append(nxt)
        level = nxt
    return tree


def main():
    print("KSR-69 offline verification")
    print("=" * 60)
    required = ["KSR69_PREREGISTRATION.json", "PREREG_SHA256.txt",
                "baseline_audit/KSR68_AUDIT.json", "rung_registry.json",
                "generation_lineage.json", "second_order_improver.json",
                "transfer_analysis.json", "negative_transfer_registry.json",
                "inheritance_validation.json", "full_cost_accounting.json",
                "heldout_results.json", "control_comparisons.json",
                "statistical_analysis.json", "plateau_recovery.json",
                "failure_registry.json", "independent_verification.json",
                "replication_instructions.md", "public_summary.md", "limitations.md",
                "manifest.json", "merkle_root.txt"]
    for n in required:
        check((HERE / n).exists(), f"present: {n}")
    if FAILS:
        return finish()

    check(sha(HERE / "KSR69_PREREGISTRATION.json") ==
          (HERE / "PREREG_SHA256.txt").read_text().strip(), "prereg hash matches")

    audit = json.loads((HERE / "baseline_audit/KSR68_AUDIT.json").read_text())
    check(audit["canonical"]["merkle_root"] ==
          "d69becea94e580f9e02c434d4a6abb5779221d4f2d66493c1c1cb04c70383bb6",
          "canonical KSR-68 Merkle root matches the brief")
    check(abs(audit["recomputed"]["gross_gain"] - 55.06175688026854) < 1e-9,
          "KSR-68 gross recomputed")
    check(abs(audit["recomputed"]["cost"] - 0.772) < 1e-12, "KSR-68 cost recomputed")
    check(abs(audit["recomputed"]["net"] - 54.28975688026854) < 1e-9,
          "KSR-68 net recomputed")
    check(audit["recomputed"]["rungs_earned"] == 100, "KSR-68 100/100")
    check(len(audit["recomputed"]["failed_attempts"]) == 3, "3 KSR-68 failed attempts")
    check(audit["recomputed"]["verifier"].startswith("58/58"), "KSR-68 verifier 58/58")
    check(audit["external_reproductions"] == 0, "KSR-68 external reproduction 0")

    reg = json.loads((HERE / "rung_registry.json").read_text())
    check(reg["target_rungs"] == 200, "target is 200")
    check(len(reg["slots"]) == 200, "200 slots")
    check(reg["inherited"] == 100, "100 inherited controlled rungs")
    check(reg["new_attempted"] == 1, "one new rung attempted")
    check(reg["new_fully_earned"] == 0, "no new fully earned rung")
    check(reg["partial"] == 1, "one partial new rung")
    check(reg["blocked"] == 99, "99 blocked rungs")
    check(reg["slots"][0]["status"] == "INHERITED_EARNED_CONTROLLED", "slot 1 inherited")
    check(reg["slots"][100]["rung"] == 101 and reg["slots"][100]["status"] == "PARTIAL",
          "rung 101 is PARTIAL")
    check(reg["slots"][101]["status"] == "BLOCKED_BY_RUNG_101", "rung 102 blocked")

    so = json.loads((HERE / "second_order_improver.json").read_text())
    check(so["cross_substrate_conclusion"] == "INERT", "cross-substrate second-order INERT")
    check(so["controlled_curriculum"]["feature_budget_final"] == 5,
          "KSR-68 feature budget 5")

    tr = json.loads((HERE / "transfer_analysis.json").read_text())
    check(tr["ksr68_transfer"]["status"] == "SIGNIFICANT_BELOW_SESOI",
          "KSR-68 transfer below SESOI")

    ind = json.loads((HERE / "independent_verification.json").read_text())
    check(ind["external_reproductions"] == 0, "external reproduction remains 0")
    check(ind["status"] == "SELF_VERIFIED_PENDING_EXTERNAL", "self-verified pending external")

    gates = json.loads((HERE / "KSR69_GATES.json").read_text()) if (HERE / "KSR69_GATES.json").exists() else None
    if gates:
        check(gates["status_line"] == STATUS, "status line exact")
        check(gates["K10"]["status"] == "FAIL", "200/200 is not claimed")
        for k in ("K0", "K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8", "K9", "K10"):
            check(k in gates, f"gate {k} present")

    public = (HERE / "public_summary.md").read_text()
    check(STATUS in public, "public summary status line")
    check("200" in public, "public summary states the 200 target")
    check("not achieved" in public.lower() or "blocked" in public.lower(),
          "public summary does not claim 200/200")

    manifest = json.loads((HERE / "manifest.json").read_text())
    for name, rec in manifest["files"].items():
        p = HERE / name
        if not p.exists():
            p = ROOT / name
        check(p.exists(), f"manifest file exists: {name}")
        if p.exists():
            check(sha(p) == rec["sha256"], f"manifest hash: {name}")
            check(p.stat().st_size == rec["bytes"], f"manifest size: {name}")
    leaves = sorted([v["sha256"] for v in manifest["files"].values()] + [sha(HERE / "manifest.json")])
    root = merkle(leaves)[-1][0]
    check((HERE / "merkle_root.txt").read_text().strip() == root, "merkle root recomputed")
    return finish()


def finish():
    print("=" * 60)
    if FAILS:
        print(f"VERIFICATION FAILED: {len(FAILS)} failure(s) out of {CHECKS} checks")
        return 1
    print(f"VERIFICATION PASSED: {CHECKS} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
