#!/usr/bin/env python3
"""Build the KSR-65 manifest, SHA256SUMS and Merkle root."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr65"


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
    stats = json.loads((OUT / "KSR65_STATISTICAL_VALIDATION.json").read_text())
    gates = json.loads((OUT / "KSR65_BREAKTHROUGH_GATES.json").read_text())
    held = json.loads((OUT / "KSR65_HELDOUT_RESULTS.json").read_text())
    mission = {
        "schema": "cain42.ksr65.mission_report.v1",
        "mission": "KSR-65",
        "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        "question": "Do composed, inherited and recursively improved adaptation, synthesis and representation mechanisms beat the strongest static combination and contribute new capability per generation?",
        "primary": stats["results"]["C2"]["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"],
        "C1": stats["results"]["C1"]["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"],
        "arm_means": {"C1": held["C1"], "C2": held["C2"]},
        "gates": {f"G{i}": gates[f"G{i}"]["status"] for i in range(12)},
        "verdict": gates["verdict"],
        "headline": "See KSR65_FINAL_REPORT.md. The primary C2 result and the C1 control are reported separately; a positive score cannot compensate for a failed critical gate.",
        "external_reproduction": "NONE",
        "model_calls": 0,
    }
    (OUT / "KSR65_MISSION_REPORT.json").write_text(json.dumps(mission, indent=1))
    config = {
        "schema": "cain42.ksr65.configuration.v1",
        "seeds": 24, "generations": 5, "candidate_budget_per_generation": 12,
        "fit_missions": 120, "val_missions": 120, "confirmatory_missions": 240,
        "variants": {"C1": {"variant": 1, "regimes": 4}, "C2": {"variant": 2, "regimes": 5}},
        "arms": ["RESET", "FIXED_ADAPTATION", "FIXED_SYNTHESIS", "FIXED_REPRESENTATION",
                 "FIXED_COMBINATION", "INHERIT_ONLY", "ADAPTIVE_ONLY", "SYNTHESIS_ONLY",
                 "REPRESENTATION_ONLY", "NO_META", "RANDOM_COMMITTED", "CHAIN", "ORACLE"],
        "factorial": "2^3 A/B/C",
        "min_promotion_gain": 0.005,
        "sesoi": 0.05,
        "salt_policy": "pre-run commitment; |dev for development, |conf for confirmatory",
        "python": __import__("sys").version.split()[0],
    }
    (OUT / "KSR65_CONFIGURATION.json").write_text(json.dumps(config, indent=1))
    names = [
        "KSR65_FORENSIC_AUDIT.json", "KSR65_CAPABILITY_MATRIX.json",
        "KSR65_PREREGISTRATION.json", "PREREG_SHA256.txt",
        "SALTS_COMMITMENT.json", "salts.json", "KSR65_RAW.json",
        "KSR65_STATISTICAL_VALIDATION.json", "KSR65_CROSS_MECHANISM_RESULTS.json",
        "KSR65_FACTORIAL_ABLATIONS.json", "KSR65_PER_RUNG_CONTRIBUTIONS.json",
        "KSR65_BREAKTHROUGH_GATES.json", "KSR65_HELDOUT_RESULTS.json",
        "KSR65_INDEPENDENT_EVALUATION.json", "KSR65_COMPOSITION_ENGINE.json",
        "KSR65_NEW_PRIMITIVES.json", "KSR65_GENERATIONAL_LINEAGE.json",
        "KSR65_FAILURE_MEMORY.json", "KSR65_RESOURCE_AUDIT.json",
        "KSR65_REPRODUCTION_PACKAGE.json", "KSR65_MISSION_REPORT.json",
        "KSR65_CONFIGURATION.json", "KSR65_FINAL_REPORT.md", "REPRODUCE.md",
        "verify_offline.py",
        "scripts/ksr65/core.py", "scripts/ksr65/run.py", "scripts/ksr65/analyze.py",
        "scripts/ksr65/evaluator_independent.py", "scripts/ksr65/pilot.py",
        "scripts/ksr65/proto_world.py",
    ]
    files = {}
    for n in names:
        p = (ROOT / n) if n.startswith("scripts/") else (OUT / n)
        if p.exists():
            files[n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    manifest = {"schema": "cain42.ksr65.manifest.v1",
                "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
                "prereg_sha256": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())["prereg_sha256"],
                "salt_commitment": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())[
                    "commitment_sha256_of_canonical_salts_json"],
                "files": files}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    # flat SHA256SUMS for the evidence-repo verifier
    with open(OUT / "SHA256SUMS", "w") as f:
        for n, rec in sorted(files.items()):
            f.write(f"{rec['sha256']}  {n}\n")
    leaves = sorted([v["sha256"] for v in files.values()] + [sha(OUT / "manifest.json")])
    tree = merkle(leaves)
    (OUT / "merkle_tree.json").write_text(json.dumps({
        "schema": "cain42.ksr65.merkle.v1",
        "leaf_definition": "sha256(file bytes), sorted; includes manifest.json",
        "levels": tree, "root": tree[-1][0]}, indent=1))
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")
    print(json.dumps({"files": len(files), "merkle_root": tree[-1][0]}, indent=1))


if __name__ == "__main__":
    main()
