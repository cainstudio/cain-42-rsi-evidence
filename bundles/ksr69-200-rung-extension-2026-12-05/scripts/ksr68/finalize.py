#!/usr/bin/env python3
"""Build the strict KSR-68 manifest, SHA256SUMS and Merkle root."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr68_strict"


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
    names = [
        "PREREGISTRATION.json", "PREREG_SHA256.txt", "SALTS_COMMITMENT.json", "salts.json",
        "PREREG_AMENDMENT_V1.json", "KSR68_RAW_PILOT.json",
        "baseline_policy.json", "baseline.json", "KSR68_RAW.json", "rung_registry.json",
        "generation_lineage.json", "second_order_improver.json", "transfer_analysis.json",
        "negative_transfer_registry.json", "research_selection.json", "invention_registry.json",
        "causal_discovery.json", "inheritance_validation.json", "full_cost_accounting.json",
        "heldout_results.json", "control_comparisons.json", "statistical_analysis.json",
        "plateau_recovery.json", "lineage_comparison.json", "failure_registry.json",
        "replication_instructions.md", "independent_verification.json", "public_summary.md",
        "KSR68_BREAKTHROUGH_GATES.json", "verify_offline.py",
        "scripts/ksr68/rung.py", "scripts/ksr68/run.py", "scripts/ksr68/analyze.py",
        "scripts/ksr68/make_baseline.py", "scripts/ksr68/finalize.py",
        "scripts/ksr65/core.py", "scripts/ksr65/run.py",
    ]
    files = {}
    for n in names:
        p = (ROOT / n) if n.startswith("scripts/") else (OUT / n)
        if p.exists():
            files[n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    manifest = {"schema": "cain42.ksr68_strict.manifest.v1",
                "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
                "prereg_sha256": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())["prereg_sha256"],
                "salt_commitment": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())[
                    "commitment_sha256_of_canonical_salts_json"],
                "files": files}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    with open(OUT / "SHA256SUMS", "w") as f:
        for n, rec in sorted(files.items()):
            f.write(f"{rec['sha256']}  {n}\n")
    leaves = sorted([v["sha256"] for v in files.values()] + [sha(OUT / "manifest.json")])
    tree = merkle(leaves)
    (OUT / "merkle_tree.json").write_text(json.dumps({
        "schema": "cain42.ksr68_strict.merkle.v1",
        "leaf_definition": "sha256(file bytes), sorted; includes manifest.json",
        "levels": tree, "root": tree[-1][0]}, indent=1))
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")
    (OUT / "MERKLE_ROOT.txt").write_text(tree[-1][0] + "\n")
    print(json.dumps({"files": len(files), "merkle_root": tree[-1][0]}, indent=1))


if __name__ == "__main__":
    main()
