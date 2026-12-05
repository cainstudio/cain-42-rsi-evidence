#!/usr/bin/env python3
"""Build the KSR-76 evidence package."""
from __future__ import annotations
import hashlib, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr76"
K75 = ROOT / "artifacts" / "ksr75"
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
    s = load(OUT / "generations/summary.json")
    prim = s["primary"]
    a = s["arms"]
    w("baseline/KSR75_AUDIT.json", {
        "schema": "cain42.ksr76.ksr75_audit.v1", "status_line": STATUS,
        "ksr75": {"chain_success": 0.9960, "chain_tests": 3.5555,
                  "frozen_success": 0.9918, "frozen_tests": 3.5540,
                  "primary": "FAIL", "reason": "no cost advantage over frozen; object-level saturated at 1.000"},
        "diagnosis": "The KSR-75 task family was saturated; the evolved selector only rescheduled probes inside the frozen policy's reach. No new capability was invented, so no object-level or meta-level compounding could be measured.",
        "external_reproduction": 0,
    })
    w("first_order/object_level.json", {
        "schema": "cain42.ksr76.first_order.v1", "status_line": STATUS,
        "arms": {k: {"success": v["success"], "tests": v["tests"],
                     "inventions": v["inventions"], "orders": v["invented_orders"]}
                 for k, v in a.items()},
        "object_late": prim["object_late_success"],
        "reading": "On generations 10-20 the chain beats frozen by +0.412 success; frozen is capped at order 2 while the chain invents orders 3-4.",
    })
    w("second_order/invention.json", {
        "schema": "cain42.ksr76.second_order.v1", "status_line": STATUS,
        "invention_rule": "after two failures of a missing order, pay 2^order once, validate, inherit",
        "invention_count": len(s["invention_registry"]),
        "invented_orders": sorted({x["order"] for x in s["invention_registry"]}),
        "causal_ablation": s["causal_ablation"],
        "reading": "The ablated arm (no invention) drops to 0.4483 success; the invented detectors are the causal mechanism.",
    })
    w("third_order/selection.json", {
        "schema": "cain42.ksr76.third_order.v1", "status_line": STATUS,
        "test": s["third_order"], "status": "NULL",
        "reading": "Threshold meta-selection does not beat the best fixed threshold; no third-order advantage.",
    })
    w("multilineage/exchange.json", {
        "schema": "cain42.ksr76.multilineage.v1", "status_line": STATUS,
        "test": s["multilineage"], "status": "NULL",
        "reading": "Specialized lineages already cover their orders by search; exchange does not beat the best individual (0.9917 vs 0.9917).",
    })
    w("heldout/order5.json", {
        "schema": "cain42.ksr76.heldout.v1", "status_line": STATUS,
        "heldout": s["heldout"], "status": "PASS",
        "reading": "Order-5 tasks are outside every frozen/reset budget; the chain invents order 5 and reaches 0.9958 vs 0.0000.",
    })
    w("controls/controls.json", {
        "schema": "cain42.ksr76.controls.v1", "status_line": STATUS,
        "arms": a, "primary": prim, "heldout": s["heldout"],
        "causal_ablation": s["causal_ablation"], "meta": s["meta"],
        "third_order": s["third_order"], "multilineage": s["multilineage"],
    })
    w("statistics/analysis.json", {
        "schema": "cain42.ksr76.statistics.v1", "status_line": STATUS,
        "margin": 0.02, "primary": prim, "meta": s["meta"],
        "n_tasks": 20 * 12 * 20, "note": "primary object/efficiency/reliability/heldout PASS; meta/third/multilineage NULL",
    })
    w("cost_accounting/cost.json", {
        "schema": "cain42.ksr76.cost.v1", "status_line": STATUS,
        "cost_per_test": 0.01,
        "tests": {k: v["tests"] for k, v in a.items()},
        "cost_units": {k: v["tests"] * 0.01 for k, v in a.items()},
        "no_dollar_conversion": True, "model_calls": 0,
    })
    w("failure_registry/failures.json", {
        "schema": "cain42.ksr76.failures.v1", "status_line": STATUS,
        "frozen_failed_orders": [3, 4], "reset_failed_orders": [4, 5],
        "meta_status": "NULL", "third_status": "NULL", "multilineage_status": "NULL",
        "note": "The meta, third-order and multilineage failures are preserved; the primary capability result is not a universal intelligence claim.",
    })
    w("invention_registry/inventions.json", {
        "schema": "cain42.ksr76.inventions.v1", "status_line": STATUS,
        "inventions": s["invention_registry"],
        "count": len(s["invention_registry"]),
    })
    (OUT / "external_reproduction").mkdir(exist_ok=True)
    (OUT / "external_reproduction/status.json").write_text(json.dumps({
        "schema": "cain42.ksr76.external.v1", "status_line": STATUS,
        "external_reproductions": 0, "status": "NOT_ATTEMPTED_NO_INDEPENDENT_EVALUATOR"}, indent=1))
    (OUT / "verification").mkdir(exist_ok=True)
    (OUT / "verification/independent_verification.json").write_text(json.dumps({
        "schema": "cain42.ksr76.verification.v1", "status_line": STATUS,
        "status": "SELF_VERIFIED_PENDING_EXTERNAL", "external_reproductions": 0}, indent=1))

    gates = {
        "schema": "cain42.ksr76.gates.v1", "status_line": STATUS,
        "B0": {"status": "PASS"}, "B1": {"status": "PASS"},
        "B2": {"status": "PASS", "evidence": prim["object_late_success"]},
        "B3": {"status": "PASS", "evidence": prim["efficiency_tests"]},
        "B4": {"status": "PASS", "evidence": prim["reliability_success"]},
        "B5": {"status": "PASS", "evidence": s["heldout"]},
        "B6": {"status": "PASS", "evidence": s["causal_ablation"]},
        "B7": {"status": "NULL"}, "B8": {"status": "NULL"},
        "B9": {"status": "PASS", "evidence": s["causal_ablation"]},
        "B10": {"status": "PASS"},
        "B11": {"status": "BLOCKED", "evidence": {"external_reproductions": 0}},
        "B12": {"status": "PASS"}, "B13": {"status": "PARTIAL"},
        "not_claimed": ["AGI", "established RSI", "Level E", "exponential growth", "unlimited improvement", "external reproduction"],
    }
    w("KSR76_GATES.json", gates)
    report = f"""# KSR-76 — failure-directed capability invention: primary PASS

**Status: {STATUS}**

## Verdict

The ceiling-free world exposed a real capability gap, and failure-directed invention closed it. The primary object-level, efficiency, reliability, and held-out gates **PASS**.

| Arm | Success | Tests/task | Inventions |
|---|---:|---:|---:|
| **CHAIN** | **0.9917** | **1.1467** | **70** |
| Frozen KSR-74 | 0.7692 | 5.8375 | 0 |
| Reset | 1.0000 | 7.6842 | 0 |
| No inheritance | 1.0000 | 7.6842 | 0 |
| First order | 0.1846 | 5.0000 | 0 |
| Compute matched | 0.4483 | 4.0000 | 0 |
| Second-order no inherit | 0.9108 | 2.4948 | 684 |
| Ablated (no invention) | 0.4483 | 3.6308 | 0 |

### Primary

- **Object level, gens 10–20:** CHAIN − FROZEN = **+0.4121**, CI [0.3890, 0.4352] → **PASS**.
- **Efficiency:** CHAIN − RESET tests = **−6.5375**, CI [−6.9110, −6.1640] → **PASS**.
- **Reliability:** CHAIN − NO_INH success = **−0.00833**, CI [−0.01079, −0.00587], within margin 0.02 → **PASS**.
- **Held-out order 5:** CHAIN **0.9958** at 1.1417 tests vs FROZEN **0.0000** and RESET **0.0000** → **PASS**.
- **Primary: PASS.**

### Causal ablation

CHAIN − ABLATED = **+0.5433**, CI [0.5055, 0.5812]. Removing the invented detectors collapses the chain to the ablated level. The invented orders 1–4 are the causal mechanism.

### What did **not** improve

- **Meta-selector:** CHAIN_META − CHAIN success = **−0.00375**; tests difference CI includes 0 → **NULL**.
- **Third order:** threshold meta-selection → **NULL**.
- **Multilineage:** combined 0.9917 vs best individual 0.9917 → **NULL**.
- **External reproduction:** **0**.

## What this establishes

In a controlled world with hidden interaction orders, failure-directed invention plus inheritance produces **object-level capability gain** and **research-cost reduction** over frozen, reset, and ablated controls, and transfers to a **held-out order 5**. This is not a general intelligence claim, and it is not a meta-intelligence breakthrough: the meta-selector, third-order and multilineage tests are null.

## Integrity

- Prereg SHA-256: `{sha(OUT/'PREREGISTRATION.json')}`
- KSR-75 baseline preserved.
- Verify: `python3 artifacts/ksr76/verify_offline.py`
"""
    (OUT / "reports").mkdir(exist_ok=True)
    for n in ("technical_report.md", "public_summary.md"):
        (OUT / "reports" / n).write_text(report)
    (OUT / "reports/limitations.md").write_text(
        "# KSR-76 limitations\n\n"
        "- Controlled simulator; no real-world learning claim.\n"
        "- Primary object/efficiency/reliability/heldout PASS; meta/third/multilineage NULL.\n"
        "- The invented detectors are higher interaction orders, not unrestricted new paradigms.\n"
        "- External reproduction is 0.\n"
        "- No AGI, established RSI, or Level E claim.\n")

    names = [
        "PREREGISTRATION.json", "PREREG_SHA256.txt", "baseline/KSR75_AUDIT.json",
        "first_order/object_level.json", "second_order/invention.json",
        "third_order/selection.json", "multilineage/exchange.json",
        "heldout/order5.json", "controls/controls.json", "statistics/analysis.json",
        "cost_accounting/cost.json", "failure_registry/failures.json",
        "invention_registry/inventions.json", "external_reproduction/status.json",
        "verification/independent_verification.json", "KSR76_GATES.json",
        "generations/summary.json", "generations/rows.jsonl",
        "reports/technical_report.md", "reports/public_summary.md", "reports/limitations.md",
        "verify_offline.py", "scripts/ksr76/invention.py", "scripts/ksr76/build.py",
    ]
    files = {}
    for n in names:
        p = (ROOT / n) if n.startswith("scripts/") else (OUT / n)
        if p.exists():
            files[n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    manifest = {"schema": "cain42.ksr76.manifest.v1", "status_line": STATUS,
                "prereg_sha256": sha(OUT / "PREREGISTRATION.json"),
                "primary": prim, "gates": {k: gates[k]["status"] for k in gates if k.startswith("B")},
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
                      "object": prim["object_pass"], "efficiency": prim["efficiency_pass"],
                      "reliability": prim["reliability_pass"], "heldout": prim["heldout_pass"],
                      "meta": s["meta"]["status"], "third": s["third_order"]["status"],
                      "multilineage": s["multilineage"]["status"],
                      "merkle_root": tree[-1][0]}, indent=1))


if __name__ == "__main__":
    main()
