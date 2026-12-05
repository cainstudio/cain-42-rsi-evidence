#!/usr/bin/env python3
"""Select the KSR-65 baseline rung for KSR-68 and freeze its hash."""
from __future__ import annotations
import hashlib, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
K65 = ROOT / "artifacts" / "ksr65"
OUT = ROOT / "artifacts" / "ksr68_strict"
OUT.mkdir(parents=True, exist_ok=True)

def main():
    raw = json.loads((K65 / "KSR65_RAW.json").read_text())
    best = None
    for suite in ("C1", "C2"):
        for row in raw["rows"][suite]:
            for g, h in enumerate(row["chain_hist"]):
                pol = h["policy"]
                if any("compose(" in a for a in pol["actions"]):
                    continue
                score = row["per_gen_scores"][g]
                if best is None or score > best["score"]:
                    best = {"suite": suite, "seed": row["seed"], "generation": g + 1,
                            "score": score, "policy": pol,
                            "source": "KSR-65 per-generation confirmatory policy"}
    if best is None:
        raise SystemExit("no non-composed KSR-65 generation found")
    spec = dict(best["policy"])
    spec.setdefault("discovered", [])
    (OUT / "baseline_policy.json").write_text(json.dumps(spec, indent=1))
    prov = {k: v for k, v in best.items() if k != "policy"}
    prov["policy_sha256"] = hashlib.sha256((OUT / "baseline_policy.json").read_bytes()).hexdigest()
    prov["source_raw_sha256"] = hashlib.sha256((K65 / "KSR65_RAW.json").read_bytes()).hexdigest()
    (OUT / "baseline.json").write_text(json.dumps(prov, indent=1))
    base = OUT / "baseline"
    base.mkdir(exist_ok=True)
    for n in ("KSR65_PREREGISTRATION.json", "KSR65_RAW.json", "KSR65_STATISTICAL_VALIDATION.json",
              "KSR65_BREAKTHROUGH_GATES.json", "KSR65_FINAL_REPORT.md", "PREREG_SHA256.txt",
              "SALTS_COMMITMENT.json"):
        src = K65 / n
        if src.exists():
            shutil.copy2(src, base / n)
    print(json.dumps(prov, indent=1))

if __name__ == "__main__":
    main()
