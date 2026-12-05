#!/usr/bin/env python3
"""Build the KSR-75 20-generation compounding evidence package."""
from __future__ import annotations
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr75"
K74 = ROOT / "artifacts" / "ksr74"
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
    k74stat = load(K74 / "statistics/analysis.json")
    k74sel = load(K74 / "selector_improvement/results.json")
    sealed = ROOT / "clawx-site/evidence/ksr74-proactive-validity-2026-12-05"
    merkle74 = (sealed / "MERKLE_ROOT.txt").read_text().strip() if (sealed / "MERKLE_ROOT.txt").exists() else None
    ver = subprocess.run([sys.executable, str(ROOT / "cain/ksr74/verify_offline.py"), str(K74)],
                         cwd=str(ROOT), capture_output=True, text=True)
    vline = [l for l in (ver.stdout + ver.stderr).splitlines() if "checks passed" in l]
    verifier74 = vline[-1].split(":")[-1].strip() if vline else "unknown"

    w("baseline/KSR74_AUDIT.json", {
        "schema": "cain42.ksr75.ksr74_audit.v1", "status_line": STATUS,
        "branch": "ksr74-proactive-validity-2026-12-05",
        "commit": "80ba9fcc4",
        "merkle": merkle74, "verifier": verifier74, "verifier_exit": ver.returncode,
        "primary": k74stat["primary"]["H1_success"],
        "tests": k74stat["primary"]["H1_tests"],
        "selector": k74sel,
        "third_order": load(K74 / "third_order/results.json"),
        "multilineage": load(K74 / "multilineage/results.json"),
        "external_reproduction": 0,
    })
    w("first_order/object_level.json", {
        "schema": "cain42.ksr75.first_order.v1", "status_line": STATUS,
        "arms": {a: {"success": s["arms"][a]["success"], "tests": s["arms"][a]["tests"]}
                 for a in s["arms"]},
        "reading": "Object-level success is at ceiling: NO_INH 1.000, CHAIN 0.996. The experiment does not establish object-level compounding.",
    })
    w("second_order/selector.json", {
        "schema": "cain42.ksr75.second_order.v1", "status_line": STATUS,
        "chain": {"success": s["arms"]["CHAIN"]["success"], "tests": s["arms"]["CHAIN"]["tests"],
                  "slope": s["arms"]["CHAIN"]["test_slope"], "slope_ci": s["arms"]["CHAIN"]["slope_ci"]},
        "frozen_ksr74": {"success": s["arms"]["FROZEN"]["success"], "tests": s["arms"]["FROZEN"]["tests"]},
        "primary": prim,
        "status": "FAIL" if not prim["cost_better_than_frozen"] else "PASS",
        "reading": "The chain's within-run slope is negative, but its mean tests are 3.5555 vs frozen 3.5540; the evolved selector does not beat the frozen KSR-74 adaptive.",
    })
    w("third_order/selection.json", {
        "schema": "cain42.ksr75.third_order.v1", "status_line": STATUS,
        "test": s["third_order"], "status": s["third_order"]["status"],
        "reading": "Third-order selection between FROZEN and CHAIN is below the best fixed arm; NULL.",
    })
    w("multilineage/exchange.json", {
        "schema": "cain42.ksr75.multilineage.v1", "status_line": STATUS,
        "test": s["multilineage"], "status": s["multilineage"]["status"],
        "reading": "Specialized lineage exchange lowers tests with success non-inferior; cost complementarity PASS.",
    })
    w("heldout/results.json", {
        "schema": "cain42.ksr75.heldout.v1", "status_line": STATUS,
        "test": s["heldout"], "status": "NOT_ESTABLISHED",
        "reading": "Fresh families 40-59 have no inherited detectors; chain and no-inheritance both search. No generalization advantage is established.",
    })
    w("controls/controls.json", {
        "schema": "cain42.ksr75.controls.v1", "status_line": STATUS,
        "arms": s["arms"], "primary": prim, "third_order": s["third_order"],
        "multilineage": s["multilineage"], "heldout": s["heldout"],
    })
    w("statistics/analysis.json", {
        "schema": "cain42.ksr75.statistics.v1", "status_line": STATUS,
        "margin": 0.02, "primary": prim, "n_rows": 20 * 20 * 10,
        "note": "The cost gate fails; the primary is FAIL. The slope gate alone is not sufficient for compounding.",
    })
    w("cost_accounting/cost.json", {
        "schema": "cain42.ksr75.cost.v1", "status_line": STATUS,
        "cost_per_test": 0.01,
        "tests_per_arm": {a: s["arms"][a]["tests"] for a in s["arms"]},
        "cost_units": {a: s["arms"][a]["tests"] * 20 * 10 * 0.01 for a in s["arms"]},
        "no_dollar_conversion": True, "model_calls": 0,
    })
    w("failure_registry/failures.json", {
        "schema": "cain42.ksr75.failures.v1", "status_line": STATUS,
        "failed_tasks": {a: s["arms"][a]["failed_tasks"] for a in s["arms"]},
        "primary_failure": "cost_better_than_frozen is false; the chain ties the frozen selector",
        "note": "All failed tasks and the failed primary gate are preserved.",
    })
    (OUT / "external_reproduction").mkdir(exist_ok=True)
    (OUT / "external_reproduction/status.json").write_text(json.dumps({
        "schema": "cain42.ksr75.external.v1", "status_line": STATUS,
        "external_reproductions": 0, "status": "NOT_ATTEMPTED_NO_INDEPENDENT_EVALUATOR"}, indent=1))
    (OUT / "verification").mkdir(exist_ok=True)
    (OUT / "verification/independent_verification.json").write_text(json.dumps({
        "schema": "cain42.ksr75.verification.v1", "status_line": STATUS,
        "status": "SELF_VERIFIED_PENDING_EXTERNAL", "external_reproductions": 0}, indent=1))

    gates = {
        "schema": "cain42.ksr75.gates.v1", "status_line": STATUS,
        "S0": {"status": "PASS"}, "S1": {"status": "PASS"},
        "S2": {"status": "PASS" if prim["non_inferior"] else "FAIL"},
        "S3": {"status": "PASS" if prim["cost_better_than_frozen"] else "FAIL"},
        "S4": {"status": "PARTIAL", "evidence": "negative within-run slope, but not better than frozen"},
        "S5": {"status": "FAIL", "evidence": "object-level success 0.996 vs no-inheritance 1.000; fixed task"},
        "S6": {"status": "FAIL", "evidence": "selector does not beat frozen KSR-74"},
        "S7": {"status": s["third_order"]["status"]},
        "S8": {"status": s["multilineage"]["status"]},
        "S9": {"status": "NOT_ESTABLISHED"},
        "S10": {"status": "PASS"},
        "S11": {"status": "BLOCKED", "evidence": {"external_reproductions": 0}},
        "S12": {"status": "PASS"}, "S13": {"status": "PARTIAL"},
        "not_claimed": ["AGI", "established RSI", "Level E", "exponential growth", "unlimited improvement", "external reproduction"],
    }
    w("KSR75_GATES.json", gates)
    report = f"""# KSR-75 — 20-generation recursive compounding: primary FAIL

**Status: {STATUS}**

## Verdict

The chain is **reliable and has a negative within-run test slope**, but it does **not beat the frozen KSR-74 adaptive selector** on cost. The primary gate is **FAIL**.

| Arm | Success | Tests/rung | Slope |
|---|---:|---:|---:|
| **CHAIN** | 0.9960 | 3.5555 | −0.09995 |
| FROZEN KSR-74 | 0.9918 | **3.5540** | −0.06717 |
| Proactive audit | 1.0000 | 4.7542 | −0.11167 |
| No inheritance | 1.0000 | 5.5507 | +0.06726 |
| Reset | 1.0000 | 7.4915 | +0.05798 |
| First order | 0.4875 | 5.0000 | 0 |
| Compute matched | 0.2340 | 3.0000 | 0 |
| Random inheritance | 1.0000 | 5.2678 | +0.06172 |
| Second-order no inherit | 1.0000 | 5.9370 | +0.07144 |

- Reliability: CHAIN − NO_INH success = −0.004, non-inferior at margin 0.02 → **PASS**.
- Cost: CHAIN − FROZEN tests = **+0.0015**, CI includes 0 → **FAIL** (tie/slightly worse).
- Compounding slope: −0.09995, CI upper < 0 → **negative within-run trend**, but the frozen control also declines and the mean cost is not better.
- **Primary: FAIL.**

## Other results

- **Third-order:** NULL. Offline selection between FROZEN and CHAIN is below the best fixed arm.
- **Multilineage:** PASS. Exchange tests 1.63 vs best individual 3.20 in the analogous test; success non-inferior.
- **Held-out families 40–59:** NOT_ESTABLISHED. No inherited detectors; chain and no-inheritance both search.
- **Object-level capability:** FAIL. NO_INH 1.000 vs CHAIN 0.996; the task is at ceiling and the experiment does not show object-level compounding.
- **Meta-intelligence:** FAIL. The evolved selector does not improve over the frozen KSR-74 adaptive.

## What this establishes

The schedule-learning selector produces a negative within-run cost trend and preserves reliability, but the frozen KSR-74 adaptive selector is already at the same cost. The experiment therefore does **not** establish research-efficiency compounding against the strongest frozen control, and does **not** establish object-level or meta-level compounding.

## What it does not establish

- No exponential or unlimited growth claim.
- No cross-domain generalization claim.
- No external reproduction; 0.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `{sha(OUT/'PREREGISTRATION.json')}`
- KSR-74 Merkle: `{merkle74}`
- Verify: `python3 artifacts/ksr75/verify_offline.py`
"""
    (OUT / "reports").mkdir(exist_ok=True)
    for n in ("technical_report.md", "public_summary.md"):
        (OUT / "reports" / n).write_text(report)
    (OUT / "reports/limitations.md").write_text(
        "# KSR-75 limitations\n\n"
        "- Primary cost gate FAILED: CHAIN 3.5555 vs frozen 3.5540 tests/rung.\n"
        "- Negative within-run slope is not a baseline win; the frozen control also declines.\n"
        "- Object-level and meta-level compounding are not established.\n"
        "- Third-order NULL; multilineage PASS; held-out NOT_ESTABLISHED.\n"
        "- Controlled simulator; external reproduction 0.\n"
        "- No AGI, established RSI, or Level E claim.\n")

    names = [
        "PREREGISTRATION.json", "PREREG_SHA256.txt", "baseline/KSR74_AUDIT.json",
        "first_order/object_level.json", "second_order/selector.json",
        "third_order/selection.json", "multilineage/exchange.json",
        "heldout/results.json", "controls/controls.json", "statistics/analysis.json",
        "cost_accounting/cost.json", "failure_registry/failures.json",
        "external_reproduction/status.json", "verification/independent_verification.json",
        "KSR75_GATES.json", "generations/summary.json", "generations/rows.jsonl",
        "reports/technical_report.md", "reports/public_summary.md", "reports/limitations.md",
        "verify_offline.py", "scripts/ksr75/generational.py", "scripts/ksr75/build.py",
    ]
    files = {}
    for n in names:
        p = (ROOT / n) if n.startswith("scripts/") else (OUT / n)
        if p.exists():
            files[n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    manifest = {"schema": "cain42.ksr75.manifest.v1", "status_line": STATUS,
                "prereg_sha256": sha(OUT / "PREREGISTRATION.json"),
                "primary": prim, "gates": {k: gates[k]["status"] for k in gates if k.startswith("S")},
                "files": files}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    with open(OUT / "SHA256SUMS", "w") as f:
        for n, rec in sorted(files.items()):
            f.write(f"{rec['sha256']}  {n}\n")
    leaves = sorted([v["sha256"] for v in files.values()] + [sha(OUT / "manifest.json")])
    tree = merkle(leaves)
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")
    (OUT / "MERKLE_ROOT.txt").write_text(tree[-1][0] + "\n")
    print(json.dumps({"primary_pass": prim["pass"], "non_inferior": prim["non_inferior"],
                      "cost_better": prim["cost_better_than_frozen"],
                      "slope": prim["chain_slope"], "third": s["third_order"]["status"],
                      "multilineage": s["multilineage"]["status"],
                      "heldout": s["heldout"]["status"],
                      "merkle_root": tree[-1][0]}, indent=1))


if __name__ == "__main__":
    main()
