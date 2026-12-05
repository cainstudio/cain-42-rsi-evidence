#!/usr/bin/env python3
"""Build the KSR-73 obsolescence/repair evidence package."""
from __future__ import annotations
import hashlib, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr73"
K72 = ROOT / "artifacts" / "ksr72"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def load(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def w(name, obj):
    p = OUT / name; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1) + "\n"); return p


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
    s = load(OUT / "obsolescence/summary.json")
    k72 = load(K72 / "baseline/KSR71_AUDIT.json")
    prim = s["primary"]
    w("baseline/KSR72_AUDIT.json", {
        "schema": "cain42.ksr73.ksr72_audit.v1", "status_line": STATUS,
        "ksr72_primary": load(K72 / "tradeoff/tradeoff_summary.json")["primary"]["confidence_vs_no_inheritance"],
        "ksr71_registry": k72["rungs_earned"], "ksr71_merkle": k72["merkle"],
        "ksr71_sealed_discrepancy": k72["verifier_discrepancy"],
        "external_reproduction": 0,
    })
    w("first_order/obsolescence.json", {
        "schema": "cain42.ksr73.first_order.v1", "status_line": STATUS,
        "policies": s["policies"],
        "reading": "STALE detectors collapse to 0.760 success; no-inheritance stays at 1.000 but costs 4.89 tests/rung.",
    })
    w("repair_registry.json", {
        "schema": "cain42.ksr73.repair_registry.v1", "status_line": STATUS,
        "changepoint": {"success": s["policies"]["CHANGEPOINT"]["success"],
                         "tests": s["policies"]["CHANGEPOINT"]["tests"],
                         "recovered_from_stale": prim["changepoint_vs_stale_success"]["mean_diff"],
                         "detection_latency_seeds": 1,
                         "failed_slots": s["policies"]["CHANGEPOINT"]["status"].get("FAILED", 0)},
        "decay": {"success": s["policies"]["DECAY"]["success"],
                  "tests": s["policies"]["DECAY"]["tests"]},
        "bayes": {"success": s["policies"]["BAYES"]["success"],
                  "tests": s["policies"]["BAYES"]["tests"]},
        "oracle_drift": {"success": s["policies"]["ORACLE_DRIFT"]["success"],
                         "tests": s["policies"]["ORACLE_DRIFT"]["tests"],
                         "note": "clears at drift but is not conjunctive-aware; not a true oracle"},
        "reading": "Change-point repair detects a failed detector in one seed and revalidates. It recovers most of the stale collapse but misses the 0.99 non-inferiority threshold.",
    })
    w("second_order/repair.json", {
        "schema": "cain42.ksr73.second_order.v1", "status_line": STATUS,
        "primary": prim,
        "status": "PARTIAL" if (prim["repair_success"] and prim["cost_superior"] and not prim["non_inferior_success"]) else (
            "PASS" if prim["pass"] else "FAIL"),
        "reading": "Repair success and cost superiority pass; non-inferiority fails (0.9831 < 0.99). The primary is FAIL, not PASS.",
    })
    w("third_order/selection.json", {
        "schema": "cain42.ksr73.third_order.v1", "status_line": STATUS,
        "test": s["third_order"], "status": s["third_order"]["status"],
        "reading": "Meta-selection over DECAY/CHANGEPOINT/BAYES/ORACLE_DRIFT is below the best fixed arm (DECAY); third-order NULL.",
    })
    w("multilineage/exchange.json", {
        "schema": "cain42.ksr73.multilineage.v1", "status_line": STATUS,
        "test": s["multilineage"], "status": s["multilineage"]["status"],
        "reading": "Two specialized lineages exchange detectors; exchange cuts tests from 3.20 to 1.63 with success non-inferior within 0.01. Cost complementarity PASS.",
    })
    w("controls/controls.json", {"schema": "cain42.ksr73.controls.v1", "status_line": STATUS,
                                 "policies": s["policies"], "primary": prim,
                                 "third_order": s["third_order"], "multilineage": s["multilineage"]})
    w("statistics/statistical_analysis.json", {
        "schema": "cain42.ksr73.stats.v1", "status_line": STATUS,
        "margin": 0.01, "primary": prim, "n_slots": 296,
        "note": "The primary non-inferiority gate fails because CHANGEPOINT success is 0.9831, below 0.99.",
    })
    w("cost_accounting/cost.json", {
        "schema": "cain42.ksr73.cost.v1", "status_line": STATUS,
        "cost_per_test": 0.01,
        "tests": {p: s["policies"][p]["tests"] for p in s["policies"]},
        "no_dollar_conversion": True,
    })
    w("failure_registry/failures.json", {
        "schema": "cain42.ksr73.failures.v1", "status_line": STATUS,
        "stale_failed_slots": s["policies"]["STALE"]["status"].get("FAILED", 0),
        "changepoint_failed_slots": s["policies"]["CHANGEPOINT"]["status"].get("FAILED", 0),
        "decay_failed_slots": s["policies"]["DECAY"]["status"].get("FAILED", 0),
        "note": "The remaining 19 CHANGEPOINT failures are the reason the 0.99 margin is missed; preserved.",
    })
    w("recovery_registry/recoveries.json", {
        "schema": "cain42.ksr73.recovery.v1", "status_line": STATUS,
        "recovered_success": prim["changepoint_vs_stale_success"],
        "detection_latency_seeds": 1,
        "cost_superiority": prim["changepoint_vs_noinh_tests"],
        "status": "PARTIAL",
    })
    w("generalization/generalization.json", {
        "schema": "cain42.ksr73.generalization.v1", "status_line": STATUS,
        "status": "NOT_TESTED",
        "reason": "no independent external task family in this controlled simulator; no cross-domain claim",
    })
    (OUT / "external_reproduction").mkdir(exist_ok=True)
    (OUT / "external_reproduction/status.json").write_text(json.dumps({
        "schema": "cain42.ksr73.external.v1", "status_line": STATUS,
        "external_reproductions": 0, "status": "NOT_ATTEMPTED_NO_INDEPENDENT_EVALUATOR"}, indent=1))
    (OUT / "verification").mkdir(exist_ok=True)
    (OUT / "verification/independent_verification.json").write_text(json.dumps({
        "schema": "cain42.ksr73.verification.v1", "status_line": STATUS,
        "status": "SELF_VERIFIED_PENDING_EXTERNAL", "external_reproductions": 0}, indent=1))

    gates = {
        "schema": "cain42.ksr73.gates.v1", "status_line": STATUS,
        "O0": {"status": "PASS", "evidence": "KSR-72 baseline preserved"},
        "O1": {"status": "PASS", "evidence": "drift world instrumented"},
        "O2": {"status": "PASS", "evidence": "STALE 0.760 success vs NO_INH 1.000"},
        "O3": {"status": "FAIL", "evidence": "CHANGEPOINT 0.9831 < 0.99 non-inferiority; repair and cost gates pass"},
        "O4": {"status": "NULL", "evidence": "third-order meta below best fixed DECAY"},
        "O5": {"status": "PASS", "evidence": "multilineage exchange tests 1.63 vs 3.20, success non-inferior"},
        "O6": {"status": "PASS"}, "O7": {"status": "PASS"},
        "O8": {"status": "BLOCKED", "evidence": {"external_reproductions": 0}},
        "O9": {"status": "PASS"}, "O10": {"status": "PARTIAL"},
        "not_claimed": ["AGI", "established RSI", "Level E", "cross-domain generalization", "external reproduction"],
    }
    w("KSR73_GATES.json", gates)
    report = f"""# KSR-73 — Obsolescence detection and autonomous repair

**Status: {STATUS}**

## Primary — FAIL (honest partial repair)

| Policy | Success | Tests/rung | Failed slots |
|---|---:|---:|---:|
| STALE (no repair) | 0.7601 | 1.0355 | 71 |
| **CHANGEPOINT (KSR-73)** | **0.9831** | **1.6566** | **19** |
| DECAY | 0.9865 | 1.6532 | 15 |
| BAYES | 0.9686 | 2.7625 | 32 |
| KSR-72 oracle-known | 1.0000 | 1.3052 | 0 |
| No inheritance | 1.0000 | 4.8922 | 0 |
| Full inheritance | 0.1041 | 1.8959 | 296 |

- Repair effect vs STALE: **+0.2230**, CI [0.1765, 0.2695] → **PASS**.
- Cost vs no-inheritance: **−3.2356** tests/rung, CI [−3.3345, −3.1368] → **PASS**.
- Non-inferiority at margin 0.01: **FAIL** (0.9831 < 0.99; gap 0.0169).
- Detection latency: **1 seed** after the first failed detector.

**The preregistered primary is FAIL.** Change-point repair recovers most of the stale collapse at low cost, but not enough to meet the 1% reliability margin. The 19 remaining failures are preserved.

## Third order — NULL

META selection over DECAY/CHANGEPOINT/BAYES/ORACLE_DRIFT = 0.9304 reward; best fixed DECAY = 0.9704. Third-order selection is **not** beneficial.

## Multilineage — PASS (cost complementarity)

Two specialized lineages (0–29, 30–59) exchange validated detectors:
- best individual: **3.2033** tests/rung
- exchange: **1.6345** tests/rung
- advantage: **−1.5688**, CI [−1.7515, −1.3861] → **PASS**
- success difference −0.0050, CI [−0.0102, +0.0002], within the 0.01 margin.

## What this establishes

- Obsolete inherited detectors can be detected from within-slot failures and repaired in one seed, recovering 0.760 → 0.983 success.
- Multilineage exchange provides a measurable cost complementarity without a material success loss.
- Third-order policy selection does **not** beat the best fixed repair policy.

## What it does not establish

- The 0.99 non-inferiority reliability target: **FAIL**.
- Cross-domain generalization: **NOT_TESTED**.
- Higher-order improvement: **NULL**.
- External reproduction: **0**.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `{sha(OUT/'PREREGISTRATION.json')}`
- Verify: `python3 artifacts/ksr73/verify_offline.py`
"""
    (OUT / "reports").mkdir(exist_ok=True)
    for n in ("technical_report.md", "public_summary.md"):
        (OUT / "reports" / n).write_text(report)
    (OUT / "reports/limitations.md").write_text(
        "# KSR-73 limitations\n\n"
        "- The primary non-inferiority gate FAILED (0.9831 < 0.99); the 19 residual failures are preserved.\n"
        "- Third-order selection is NULL; multilineage cost complementarity PASSES.\n"
        "- Controlled simulator; no cross-domain generalization claim.\n"
        "- External reproduction is 0.\n"
        "- KSR-71 411/500 and its sealed discrepancy are preserved.\n"
        "- No AGI, established RSI, or Level E claim.\n")

    names = [
        "PREREGISTRATION.json", "PREREG_SHA256.txt", "baseline/KSR72_AUDIT.json",
        "first_order/obsolescence.json", "repair_registry.json",
        "second_order/repair.json", "third_order/selection.json",
        "multilineage/exchange.json", "controls/controls.json",
        "statistics/statistical_analysis.json", "cost_accounting/cost.json",
        "failure_registry/failures.json", "recovery_registry/recoveries.json",
        "generalization/generalization.json", "external_reproduction/status.json",
        "verification/independent_verification.json", "KSR73_GATES.json",
        "obsolescence/summary.json", "obsolescence/rows.jsonl",
        "reports/technical_report.md", "reports/public_summary.md", "reports/limitations.md",
        "verify_offline.py", "scripts/ksr73/obsolescence.py", "scripts/ksr73/build.py",
    ]
    files = {}
    for n in names:
        p = (ROOT / n) if n.startswith("scripts/") else (OUT / n)
        if p.exists():
            files[n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    manifest = {"schema": "cain42.ksr73.manifest.v1", "status_line": STATUS,
                "prereg_sha256": sha(OUT / "PREREGISTRATION.json"),
                "primary": prim, "gates": {k: gates[k]["status"] for k in gates if k.startswith("O")},
                "files": files}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    with open(OUT / "SHA256SUMS", "w") as f:
        for n, rec in sorted(files.items()):
            f.write(f"{rec['sha256']}  {n}\n")
    leaves = sorted([v["sha256"] for v in files.values()] + [sha(OUT / "manifest.json")])
    tree = merkle(leaves)
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")
    (OUT / "MERKLE_ROOT.txt").write_text(tree[-1][0] + "\n")
    print(json.dumps({"primary_pass": prim["pass"],
                      "non_inferior": prim["non_inferior_success"],
                      "repair": prim["repair_success"],
                      "third": s["third_order"]["status"],
                      "multilineage": s["multilineage"]["status"],
                      "merkle_root": tree[-1][0]}, indent=1))


if __name__ == "__main__":
    main()
