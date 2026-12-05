#!/usr/bin/env python3
"""KSR-70 offline verifier. Standard library only. No network."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAILS, CHECKS = [], 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg); print("FAIL:", msg)
    else:
        print("ok:", msg)


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def merkle(leaves):
    level = list(leaves); tree = [level]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            nxt.append(level[i] if i + 1 == len(level)
                       else hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest())
        tree.append(nxt); level = nxt
    return tree


def main():
    print("KSR-70 offline verification"); print("=" * 60)
    required = ["KSR70_PREREGISTRATION.json", "PREREG_SHA256.txt",
                "baseline_audit/KSR68_AUDIT.json", "baseline_audit/KSR69_AUDIT.json",
                "canonical_rung_registry.json", "generation_lineage.json",
                "failure_diagnosis.json", "recovery_registry.json",
                "second_order_improver.json", "nonstationary_adaptation.json",
                "compositional_intelligence.json", "feature_search.json",
                "invention_registry.json", "transfer_analysis.json",
                "negative_transfer_registry.json", "inheritance_validation.json",
                "full_cost_accounting.json", "heldout_results.json",
                "control_comparisons.json", "statistical_analysis.json",
                "plateau_recovery.json", "independent_verification.json",
                "replication_instructions.md", "public_summary.md", "limitations.md",
                "KSR70_GATES.json", "manifest.json", "merkle_root.txt"]
    for n in required:
        check((HERE / n).exists(), f"present: {n}")
    if FAILS:
        return finish()
    check(sha(HERE / "KSR70_PREREGISTRATION.json") ==
          (HERE / "PREREG_SHA256.txt").read_text().strip(), "prereg hash matches")

    a68 = json.loads((HERE / "baseline_audit/KSR68_AUDIT.json").read_text())
    check(a68["rungs_earned"] == 100, "KSR-68 100/100")
    check(abs(a68["gross_gain"] - 55.06175688026854) < 1e-9, "KSR-68 gross")
    check(abs(a68["cost"] - 0.772) < 1e-12, "KSR-68 cost")
    check(abs(a68["net"] - 54.28975688026854) < 1e-9, "KSR-68 net")
    check(a68["canonical_merkle"] ==
          "d69becea94e580f9e02c434d4a6abb5779221d4f2d66493c1c1cb04c70383bb6",
          "KSR-68 canonical Merkle")
    check(a68["verifier"].startswith("58/58"), "KSR-68 verifier 58/58")
    check(len(a68["failed_attempts"]) == 3, "3 KSR-68 failed attempts")

    a69 = json.loads((HERE / "baseline_audit/KSR69_AUDIT.json").read_text())
    check(a69["earned_total"] == 105, "KSR-69 total 105")
    check(a69["attempted"] == 20, "20 KSR-69 attempts")
    check(a69["earned_new"] == 5, "5 KSR-69 new earned")
    check(a69["failed_or_partial"] == 11, "11 failed/partial")
    check(a69["declined"] == 4, "4 correctly declined")
    check(a69["not_run"] == 80, "80 not run")
    c69 = a69["controls"]
    check(abs(c69["CHAIN_vs_FIRST_ORDER"]["mean_diff"] - 0.19724334476147776) < 1e-9,
          "CHAIN vs FIRST_ORDER 0.1972")
    check(abs(c69["CHAIN_vs_RANDOM_FEATURE"]["mean_diff"] - 0.1161767817482326) < 1e-9,
          "CHAIN vs RANDOM_FEATURE 0.1162")
    check(abs(c69["CHAIN_vs_COMPUTE_MATCHED"]["mean_diff"] - 0.19866356149362083) < 1e-9,
          "CHAIN vs COMPUTE_MATCHED 0.1987")
    check(c69["CHAIN_vs_FIRST_ORDER"]["n"] == 180, "n=180")
    check(a69["external_reproductions"] == 0, "KSR-69 external 0")

    reg = json.loads((HERE / "canonical_rung_registry.json").read_text())
    check(reg["target"] == 200, "target 200")
    check(len(reg["slots"]) == 200, "200 slots")
    check(reg["earned"] == 112, "112 earned")
    check(reg["partial"] == 4, "4 partial")
    check(reg["declined"] == 4, "4 declined")
    check(reg["not_run"] == 80, "80 not run")
    check(reg["failed"] == 0, "0 still failed")
    check(reg["recovered"] == 7, "7 recovered")
    check(reg["slots"][0]["status"] == "INHERITED_KSR68_EARNED", "slot 1 inherited")
    check(reg["slots"][100]["status"] == "RECOVERED_EARNED", "slot 101 recovered")
    check(reg["slots"][120]["status"] == "NOT_RUN", "slot 121 not run")

    rec = json.loads((HERE / "recovery_registry.json").read_text())["summary"]
    check(rec["slots_attempted"] == 15, "15 recovery attempts")
    check(rec["recovered_earned"] == 7, "7 recovery earned")
    check(rec["partial"] == 4, "4 recovery partial")
    check(rec["decline_upheld"] == 4, "4 declines upheld")
    check(rec["still_failed"] == 0, "0 still failed")

    tr = json.loads((HERE / "transfer_analysis.json").read_text())
    check(tr["ksr68_no_filter_transfer"] == 0.0302, "KSR-68 transfer 0.0302")
    check(tr["practical_transfer"] == "NOT_ESTABLISHED", "practical transfer not established")

    ind = json.loads((HERE / "independent_verification.json").read_text())
    check(ind["external_reproductions"] == 0, "external reproduction 0")
    check(ind["status"] == "SELF_VERIFIED_PENDING_EXTERNAL", "self-verified pending external")

    gates = json.loads((HERE / "KSR70_GATES.json").read_text())
    check(gates["status_line"] == STATUS, "status line")
    check(gates["T10"]["status"] == "FAIL", "200/200 not claimed")
    pub = (HERE / "public_summary.md").read_text()
    check("112/200" in pub, "public summary states 112/200")
    check("not 200" in pub.lower() or "80 slots" in pub.lower(), "public summary does not claim 200")

    manifest = json.loads((HERE / "manifest.json").read_text())
    for name, rec_ in manifest["files"].items():
        p = HERE / name
        if not p.exists():
            p = ROOT / name
        check(p.exists(), f"manifest file exists: {name}")
        if p.exists():
            check(sha(p) == rec_["sha256"], f"manifest hash: {name}")
            check(p.stat().st_size == rec_["bytes"], f"manifest size: {name}")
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
