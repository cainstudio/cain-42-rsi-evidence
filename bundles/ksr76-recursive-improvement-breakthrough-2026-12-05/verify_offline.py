#!/usr/bin/env python3
"""KSR-76 offline verifier. Standard library only. No network."""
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
    print("KSR-76 offline verification"); print("=" * 60)
    required = ["PREREGISTRATION.json", "PREREG_SHA256.txt", "baseline/KSR75_AUDIT.json",
                "first_order/object_level.json", "second_order/invention.json",
                "third_order/selection.json", "multilineage/exchange.json",
                "heldout/order5.json", "controls/controls.json",
                "statistics/analysis.json", "cost_accounting/cost.json",
                "failure_registry/failures.json", "invention_registry/inventions.json",
                "external_reproduction/status.json",
                "verification/independent_verification.json", "KSR76_GATES.json",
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
    check(prim["object_pass"] is True, "object-level PASS")
    check(prim["efficiency_pass"] is True, "efficiency PASS")
    check(prim["reliability_pass"] is True, "reliability non-inferior PASS")
    check(prim["heldout_pass"] is True, "heldout order-5 PASS")
    check(prim["pass"] is True, "primary PASS")
    check(s["arms"]["CHAIN"]["success"] > 0.98, "CHAIN success > 0.98")
    check(s["arms"]["CHAIN"]["tests"] < 1.3, "CHAIN tests < 1.3")
    check(s["arms"]["FROZEN"]["success"] < 0.8, "FROZEN cap reproduced")
    check(s["arms"]["ABLATED"]["success"] < 0.5, "ablation collapse reproduced")
    check(s["causal_ablation"]["ci95"][0] > 0, "causal ablation CI > 0")
    check(s["meta"]["status"] == "NULL", "meta selector NULL")
    check(s["third_order"]["status"] == "NULL", "third-order NULL")
    check(s["multilineage"]["status"] == "NULL", "multilineage NULL")
    check(s["heldout"]["CHAIN"]["success"] > 0.99, "heldout chain > 0.99")
    check(s["heldout"]["FROZEN"]["success"] == 0.0, "heldout frozen 0")
    check(s["heldout"]["RESET"]["success"] == 0.0, "heldout reset 0")

    gates = json.loads((HERE / "KSR76_GATES.json").read_text())
    check(gates["status_line"] == STATUS, "status line")
    for k in ("B2", "B3", "B4", "B5", "B6", "B9"):
        check(gates[k]["status"] == "PASS", f"{k} PASS")
    for k in ("B7", "B8"):
        check(gates[k]["status"] == "NULL", f"{k} NULL")
    check(gates["B11"]["status"] == "BLOCKED", "B11 external blocked")
    pub = (HERE / "reports/public_summary.md").read_text()
    check("primary PASS" in pub.lower() or "primary: pass" in pub.lower(), "public summary states primary PASS")
    check("NULL" in pub, "public summary reports nulls")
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
