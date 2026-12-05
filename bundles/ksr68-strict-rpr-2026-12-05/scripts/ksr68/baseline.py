#!/usr/bin/env python3
"""KSR-68 Phase 0: preserve and reproduce the sealed KSR-66 baseline."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "artifacts" / "ksr66"
OUT = ROOT / "artifacts" / "ksr68_independent"
BASE = OUT / "baseline"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    BASE.mkdir(parents=True, exist_ok=True)
    sealed = {p.name: p for p in SRC.glob("krs66_*") if p.is_file()}
    if not sealed:
        raise SystemExit("sealed KSR-66 package not found")
    # Preserve the exact sealed files needed to reproduce the baseline.
    keep = [n for n in sealed if any(k in n for k in
            ("final_verdict", "statistical_report", "raw_rows", "preregistration",
             "editor_advantage", "compounding_trajectory", "cross_lineage",
             "transfer_results", "memory_results", "ablation_results",
             "mission_manifest", "merkle_root", "replication_manifest",
             "governance_check", "resource_accounting"))]
    files = {}
    for n in sorted(keep):
        dst = BASE / "sealed" / n
        dst.parent.mkdir(exist_ok=True)
        shutil.copy2(sealed[n], dst)
        files[f"sealed/{n}"] = {"sha256": sha(dst), "bytes": dst.stat().st_size}
    # Run the sealed verifier and capture its exact verdict.
    verifier = SRC / "verify_offline.py"
    proc = subprocess.run([sys.executable, str(verifier)], capture_output=True, text=True)
    try:
        verification = json.loads(proc.stdout)
    except Exception:
        verification = {"returncode": proc.returncode,
                        "stdout_tail": proc.stdout[-2000:],
                        "stderr_tail": proc.stderr[-2000:]}
    # Detect post-seal mutations without repairing them.
    mutations = []
    fh_path = SRC / "krs66_file_hashes.json"
    if fh_path.exists():
        fh = json.loads(fh_path.read_text())
        for name, expected in fh.get("hashes", {}).items():
            p = SRC / name
            if not p.exists():
                mutations.append({"file": name, "status": "missing"})
                continue
            got = sha(p)
            exp = expected if isinstance(expected, str) else expected.get("sha256")
            if got != exp:
                mutations.append({"file": name, "status": "hash_mismatch",
                                  "expected": exp, "actual": got})
    verdict = json.loads((SRC / "krs66_final_verdict.json").read_text())
    prereg = json.loads((SRC / "krs66_preregistration.json").read_text())
    config = {
        "schema": "cain42.ksr68.baseline_config.v1",
        "status_line": STATUS,
        "source": "artifacts/ksr66/krs66_*",
        "sealed_verdict": verdict.get("verdict"),
        "functional_rungs_verified": verdict.get("functional_rungs_verified"),
        "preregistration": prereg,
        "verification": verification,
        "post_seal_mutations": mutations,
        "known_failures": [
            "second-order improver inert",
            "chain regresses through negative transfer",
            "improvement advantage does not survive full discovery cost",
        ],
    }
    (BASE / "baseline_config.json").write_text(json.dumps(config, indent=1, sort_keys=True) + "\n")
    files["baseline_config.json"] = {"sha256": sha(BASE / "baseline_config.json"),
                                     "bytes": (BASE / "baseline_config.json").stat().st_size}
    manifest = {
        "schema": "cain42.ksr68.baseline_manifest.v1",
        "status_line": STATUS,
        "source_package": "artifacts/ksr66/krs66_*",
        "source_commit": verdict.get("source_commit", "see sealed manifest"),
        "reproduced": bool(verification.get("ok")),
        "partial_reproduction": bool(verification.get("n_failed", 1) <= 1),
        "post_seal_mutations": mutations,
        "verifier_checks": verification.get("n_checks"),
        "verifier_failed": verification.get("n_failed"),
        "files": files,
        "note": "The sealed first-order compounding result is the earned baseline. It is preserved, not rewritten.",
    }
    (BASE / "baseline_manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    (BASE / "post_seal_mutations.json").write_text(json.dumps({
        "schema": "cain42.ksr68.post_seal_mutations.v1",
        "status_line": STATUS,
        "mutations": mutations,
        "decision": "preserve the mismatch; do not rewrite the sealed evidence",
    }, indent=1, sort_keys=True) + "\n")
    (OUT / "baseline_reproduction.json").write_text(json.dumps({
        "schema": "cain42.ksr68.baseline_reproduction.v1", "status_line": STATUS,
        "verifier": verification, "baseline_manifest": manifest,
    }, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"reproduced": manifest["reproduced"],
                      "checks": manifest["verifier_checks"],
                      "failed": manifest["verifier_failed"],
                      "sealed_verdict": verdict.get("verdict")}, indent=1))


if __name__ == "__main__":
    main()
