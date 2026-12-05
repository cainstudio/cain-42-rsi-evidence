#!/usr/bin/env python3
"""KSR-73 offline verifier. Standard library only. No network."""
from __future__ import annotations
import hashlib, json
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
    print("KSR-73 offline verification"); print("=" * 60)
    required = ["PREREGISTRATION.json", "PREREG_SHA256.txt", "baseline/KSR72_AUDIT.json",
                "first_order/obsolescence.json", "repair_registry.json",
                "second_order/repair.json", "third_order/selection.json",
                "multilineage/exchange.json", "controls/controls.json",
                "statistics/statistical_analysis.json", "cost_accounting/cost.json",
                "failure_registry/failures.json", "recovery_registry/recoveries.json",
                "generalization/generalization.json", "external_reproduction/status.json",
                "verification/independent_verification.json", "KSR73_GATES.json",
                "obsolescence/summary.json", "reports/public_summary.md",
                "manifest.json", "merkle_root.txt"]
    for n in required:
        check((HERE / n).exists(), f"present: {n}")
    if FAILS:
        return finish()
    check(sha(HERE / "PREREGISTRATION.json") ==
          (HERE / "PREREG_SHA256.txt").read_text().strip(), "prereg hash matches")

    s = json.loads((HERE / "obsolescence/summary.json").read_text())
    prim = s["primary"]
    check(prim["repair_success"] is True, "repair success vs STALE PASS")
    check(prim["cost_superior"] is True, "cost superiority PASS")
    check(prim["non_inferior_success"] is False, "non-inferiority FAIL recorded")
    check(prim["pass"] is False, "primary is FAIL, not PASS")
    check(s["policies"]["STALE"]["success"] < 0.8, "STALE collapse reproduced")
    check(s["policies"]["CHANGEPOINT"]["success"] > 0.98, "change-point recovery > 0.98")
    check(s["policies"]["CHANGEPOINT"]["success"] < 0.99, "change-point below 0.99 margin")
    check(s["third_order"]["status"] == "NULL", "third-order NULL")
    check(s["multilineage"]["status"] == "PASS", "multilineage cost complementarity PASS")
    check(s["multilineage"]["tests_advantage"]["ci95"][1] < 0, "multilineage tests CI < 0")

    gates = json.loads((HERE / "KSR73_GATES.json").read_text())
    check(gates["status_line"] == STATUS, "status line")
    check(gates["O3"]["status"] == "FAIL", "O3 primary FAIL")
    check(gates["O4"]["status"] == "NULL", "O4 third-order NULL")
    check(gates["O5"]["status"] == "PASS", "O5 multilineage PASS")
    check(gates["O8"]["status"] == "BLOCKED", "O8 external blocked")
    pub = (HERE / "reports/public_summary.md").read_text()
    check("FAIL" in pub and "0.9831" in pub, "public summary reports the failure")
    check("500/500" not in pub, "no 500/500 claim")
    ext = json.loads((HERE / "external_reproduction/status.json").read_text())
    check(ext["external_reproductions"] == 0, "external reproduction 0")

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
        print(f"VERIFICATION FAILED: {len({*FAILS})} unique failure(s) out of {CHECKS} checks")
        return 1
    print(f"VERIFICATION PASSED: {CHECKS} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
