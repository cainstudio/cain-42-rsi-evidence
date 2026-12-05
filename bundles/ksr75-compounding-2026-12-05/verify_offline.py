#!/usr/bin/env python3
"""KSR-75 offline verifier. Standard library only. No network."""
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
    print("KSR-75 offline verification"); print("=" * 60)
    required = ["PREREGISTRATION.json", "PREREG_SHA256.txt", "baseline/KSR74_AUDIT.json",
                "first_order/object_level.json", "second_order/selector.json",
                "third_order/selection.json", "multilineage/exchange.json",
                "heldout/results.json", "controls/controls.json",
                "statistics/analysis.json", "cost_accounting/cost.json",
                "failure_registry/failures.json", "external_reproduction/status.json",
                "verification/independent_verification.json", "KSR75_GATES.json",
                "generations/summary.json", "reports/public_summary.md",
                "manifest.json", "merkle_root.txt"]
    for n in required:
        check((HERE / n).exists(), f"present: {n}")
    if FAILS:
        return finish()
    check(sha(HERE / "PREREGISTRATION.json") ==
          (HERE / "PREREG_SHA256.txt").read_text().strip(), "prereg hash matches")

    s = json.loads((HERE / "generations/summary.json").read_text())
    prim = s["primary"]
    check(prim["non_inferior"] is True, "reliability non-inferior PASS")
    check(prim["cost_better_than_frozen"] is False, "cost gate FAIL recorded")
    check(prim["compounding_slope"] is True, "negative within-run slope recorded")
    check(prim["pass"] is False, "primary is FAIL, not PASS")
    check(s["arms"]["CHAIN"]["tests"] > s["arms"]["FROZEN"]["tests"], "chain does not beat frozen tests")
    check(s["arms"]["NO_INH"]["success"] == 1.0, "no-inheritance reliability")
    check(s["arms"]["CHAIN"]["success"] < 1.0, "chain object-level below no-inheritance")
    check(s["third_order"]["status"] == "NULL", "third-order NULL")
    check(s["multilineage"]["status"] == "PASS", "multilineage PASS")
    check(s["heldout"]["status"] == "NOT_ESTABLISHED", "heldout NOT_ESTABLISHED")

    gates = json.loads((HERE / "KSR75_GATES.json").read_text())
    check(gates["status_line"] == STATUS, "status line")
    check(gates["S3"]["status"] == "FAIL", "S3 cost FAIL")
    check(gates["S5"]["status"] == "FAIL", "S5 object-level FAIL")
    check(gates["S6"]["status"] == "FAIL", "S6 meta FAIL")
    check(gates["S7"]["status"] == "NULL", "S7 third NULL")
    check(gates["S8"]["status"] == "PASS", "S8 multilineage PASS")
    check(gates["S11"]["status"] == "BLOCKED", "S11 external blocked")
    pub = (HERE / "reports/public_summary.md").read_text()
    check("FAIL" in pub and "3.5555" in pub, "public summary reports failure")
    check("500/500" not in pub, "no 500/500 claim")
    ext = json.loads((HERE / "external_reproduction/status.json").read_text())
    check(ext["external_reproductions"] == 0, "external 0")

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
        print(f"VERIFICATION FAILED: {len(set(FAILS))} unique failure(s) out of {CHECKS} checks")
        return 1
    print(f"VERIFICATION PASSED: {CHECKS} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
