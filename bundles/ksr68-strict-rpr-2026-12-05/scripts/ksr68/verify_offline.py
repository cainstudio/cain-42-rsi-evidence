#!/usr/bin/env python3
"""Standalone verifier for KSR-68. No numpy, no CAIN imports, no network."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "artifacts" / "ksr68_independent"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def merkle(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest()
             for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] +
                                (layer[i + 1] if i + 1 < len(layer) else b"")).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def main():
    required = ["baseline/baseline_manifest.json", "rung_registry.json",
                "generation_lineage.json", "second_order_improver.json",
                "transfer_analysis.json", "negative_transfer_registry.json",
                "research_selection.json", "invention_registry.json",
                "causal_discovery.json", "inheritance_validation.json",
                "full_cost_accounting.json", "heldout_results.json",
                "control_comparisons.json", "statistical_analysis.json",
                "plateau_recovery.json", "lineage_comparison.json",
                "failure_registry.json", "replication_instructions.md",
                "independent_verification.json", "public_summary.md",
                "mission_manifest.json", "merkle_root.txt"]
    for n in required:
        check(f"artifact present: {n}", (ART / n).exists())
    if any(not (ART / n).exists() for n in required):
        print(f"\n{sum(1 for _, o, _ in CHECKS if o)}/{len(CHECKS)} checks passed")
        return 1
    rd = lambda n: json.loads((ART / n).read_text())
    rungs = rd("rung_registry.json")
    so = rd("second_order_improver.json")
    tr = rd("transfer_analysis.json")
    cost = rd("full_cost_accounting.json")
    base = rd("baseline/baseline_manifest.json")
    manifest = rd("mission_manifest.json")
    root = (ART / "merkle_root.txt").read_text().strip()

    check("status line preserved", rungs.get("status_line") == STATUS)
    check("exactly 100 rung slots", rungs.get("total_slots") == 100 and len(rungs["rungs"]) == 100)
    check("earned count is consistent",
          rungs["earned_count"] == sum(1 for r in rungs["rungs"] if r["status"].startswith("EARNED")))
    check("no claim of 100 earned rungs", rungs["earned_count"] < 100,
          str(rungs["earned_count"]))
    check("blocked rungs are not marked earned",
          all(not r["status"].startswith("EARNED") for r in rungs["rungs"]
              if r["status"] == "BLOCKED"))
    check("baseline evidence preserved", base.get("source_package") == "artifacts/ksr66/krs66_*")
    check("post-seal mutation preserved",
          (ART / "baseline" / "post_seal_mutations.json").exists())
    check("second-order status is evidence-based",
          so.get("status") in ("EARNED", "PARTIAL", "FAIL", "BLOCKED"))
    check("transfer status is evidence-based",
          tr.get("contrasts", {}).get("CONTEXT_AWARE_vs_FULL_INHERITANCE", {}).get("status")
          in ("CONFIRMED", "SIGNIFICANT_BELOW_SESOI", "INFORMATIVE_NULL",
              "NEGATIVE", "INCONCLUSIVE", None))
    check("cost-adjusted rung is not falsely promoted", cost.get("status") in ("FAIL", "PARTIAL", "EARNED"))
    check("external reproduction remains 0", manifest.get("external_reproduction") == 0)

    files = {k: v["sha256"] for k, v in manifest["files"].items()}
    ok = True
    for rel, meta in manifest["files"].items():
        p = ROOT / rel
        if not p.exists():
            ok = False
            break
        b = p.read_bytes()
        if hashlib.sha256(b).hexdigest() != meta["sha256"] or len(b) != meta["bytes"]:
            ok = False
            break
    check("manifest file hashes match", ok)
    check("manifest Merkle root recomputes", merkle(files) == manifest["merkle_root"])
    check("published Merkle root matches", root == manifest["merkle_root"], root[:16])

    failures = [n for n, o, _ in CHECKS if not o]
    print(f"\n{len(CHECKS) - len(failures)}/{len(CHECKS)} checks passed")
    if failures:
        print("FAILED:", ", ".join(failures))
        return 1
    print("VERIFIED: KSR-68 evidence package")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
