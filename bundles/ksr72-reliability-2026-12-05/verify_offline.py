#!/usr/bin/env python3
"""KSR-72 offline verifier. Standard library only. No network."""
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
    print("KSR-72 offline verification"); print("=" * 60)
    required = ["PREREGISTRATION.json", "PREREG_SHA256.txt",
                "baseline/KSR71_AUDIT.json", "curriculum/canonical_registry_500.json",
                "rung_registry/rungs.jsonl", "generation_lineage/generations.json",
                "first_order/ksr71_baseline.json", "second_order/reliability_policy.json",
                "higher_order/third_order.json", "autonomous_research/selection.json",
                "invention_registry/inventions.json", "causal_discovery/ablation.json",
                "feature_search/efficiency.json", "nonstationary/conditions.json",
                "conjunctive/conditions.json", "compositional/conditions.json",
                "memory_inheritance/inheritance.json", "negative_transfer/negative_transfer.json",
                "multilineage/multilineage.json", "transfer/transfer.json",
                "ablation/policies.json", "controls/controls.json",
                "statistics/statistical_analysis.json", "cost_accounting/cost.json",
                "failure_registry/failures.json", "recovery_registry/recoveries.json",
                "checkpoints/run.json", "external_reproduction/status.json",
                "verification/independent_verification.json", "KSR72_GATES.json",
                "tradeoff/tradeoff_summary.json", "reports/public_summary.md",
                "manifest.json", "merkle_root.txt"]
    for n in required:
        check((HERE / n).exists(), f"present: {n}")
    if FAILS:
        return finish()
    check(sha(HERE / "PREREGISTRATION.json") ==
          (HERE / "PREREG_SHA256.txt").read_text().strip(), "prereg hash matches")

    base = json.loads((HERE / "baseline/KSR71_AUDIT.json").read_text())
    check(base["rungs_earned"] == 411, "KSR-71 411/500 baseline")
    check(base["rungs_total"] == 500, "KSR-71 500 positions")
    check(base["merkle"] ==
          "4ce16723c1d6ee70f188016de340a86710655f00f1c988f15269f6b539725807",
          "KSR-71 Merkle")
    check(base["verifier_reported"].startswith("39/39"), "KSR-71 reported verifier 39/39")
    check("36/39" in base["verifier_sealed_reproduced"], "KSR-71 sealed reproduction discrepancy recorded")
    check(base["status_counts"]["FAILED"] == 26, "26 KSR-71 failed")
    check(base["status_counts"]["INVALID_NO_HEADROOM"] == 55, "55 invalid")
    check(base["status_counts"]["DECLINED_CORRECT"] == 8, "8 declined")
    check(base["external_reproduction"] == 0, "KSR-71 external 0")

    reg = json.loads((HERE / "curriculum/canonical_registry_500.json").read_text())
    check(reg["earned_total"] == 411, "KSR-72 preserves 411/500")
    check(len(reg["slots"]) == 500, "500 registry slots")

    tr = json.loads((HERE / "tradeoff/tradeoff_summary.json").read_text())
    prim = tr["primary"]["confidence_vs_no_inheritance"]
    check(prim["non_inferior"] is True, "primary non-inferiority PASS")
    check(prim["cost_superior"] is True, "primary cost superiority PASS")
    check(abs(prim["mean_diff"]) < 1e-12, "CONFIDENCE success 1.000")
    check(prim["tests_ci95"][1] < 0, "tests advantage CI upper < 0")
    check(tr["primary"]["ksr71_vs_no_inheritance"]["non_inferior_at_margin"] is False,
          "KSR-71 baseline fails the 0.01 margin")
    check(tr["policies"]["CONFIDENCE"]["success"] == 1.0, "CONFIDENCE success 1.0")
    check(tr["policies"]["FULL"]["success"] < 0.2, "full inheritance collapses")
    check(tr["policies"]["COMPUTE"]["success"] < 0.3, "compute-matched flat collapses")
    check(tr["policies"]["NO_INH"]["success"] == 1.0, "no-inheritance reliable")

    third = json.loads((HERE / "higher_order/third_order.json").read_text())
    check(third["status"] == "NO_ADVANTAGE", "third-order no advantage")
    ml = json.loads((HERE / "multilineage/multilineage.json").read_text())
    check(ml["status"] == "NOT_TESTED", "multilineage not tested")
    ext = json.loads((HERE / "external_reproduction/status.json").read_text())
    check(ext["external_reproductions"] == 0, "external reproduction 0")

    gates = json.loads((HERE / "KSR72_GATES.json").read_text())
    check(gates["status_line"] == STATUS, "status line")
    check(gates["G0"]["status"] == "PARTIAL", "G0 baseline integrity PARTIAL (sealed discrepancy)")
    check(gates["G1"]["status"] == "PARTIAL", "G1 KSR-71 registry PARTIAL (sealed discrepancy)")
    check(gates["G5"]["status"] == "PASS", "G5 second-order PASS")
    check(gates["G6"]["status"] == "NULL", "G6 third-order NULL")
    check(gates["G15"]["status"] == "NOT_TESTED", "G15 multilineage NOT_TESTED")
    for i in range(24):
        check(f"G{i}" in gates, f"gate G{i} present")
    pub = (HERE / "reports/public_summary.md").read_text()
    check("411/500" in pub, "public summary preserves 411/500")
    check("500/500" not in pub, "public summary does not claim 500/500")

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
