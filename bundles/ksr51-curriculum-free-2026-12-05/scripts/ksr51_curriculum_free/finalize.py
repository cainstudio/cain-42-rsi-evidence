#!/usr/bin/env python3
"""Finalize KSR-51 curriculum-free evidence.

Reads the raw JSONL produced by run.py and writes the result, gates,
reproduction notes, manifest and Merkle root. Does not touch the raw data.
Deterministic.

    python3 scripts/ksr51_curriculum_free/finalize.py
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr51_curriculum_free"
SESOI = 0.05
ARMS = ("GENERIC", "NO_NOVELTY", "FIXED_MIX", "RANDOM_MIX")
STATUS_LINE = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"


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


def gate(st):
    mde = st["mde80"] <= SESOI
    effect = st["mean_diff"] >= SESOI
    ci = st["ci95"][0] > 0.0
    verdict = "PASS" if (mde and effect and ci) else (
        "NEGATIVE" if (mde and st["mean_diff"] <= -SESOI and st["ci95"][1] < 0.0) else "NULL")
    return {"mde80_gate_pass": mde, "effect_ge_sesoi": effect,
            "ci_lower_positive": ci, "verdict": verdict,
            "mean_diff": st["mean_diff"], "ci95": st["ci95"],
            "mde80": st["mde80"], "p": st["p"]}


def main() -> int:
    seeds = [json.loads(l) for l in (OUT / "raw_seed_summary.jsonl").read_text().splitlines() if l.strip()]
    evals = [json.loads(l) for l in (OUT / "raw_evaluations.jsonl").read_text().splitlines() if l.strip()]
    stats = json.loads((OUT / "paired_stats.json").read_text())
    prereg_manifest = json.loads((OUT / "PREREG_MANIFEST.json").read_text())

    arm_score = {a: statistics.mean(s["arms"][a]["held_mean"] for s in seeds) for a in ARMS}
    arm_regret = {a: 1.0 - arm_score[a] for a in ARMS}
    recovery = {a: {
        "intermediate_in_selected": sum(s["arms"][a]["selected_has_intermediate"] for s in seeds),
        "intermediate_evaluated": sum(s["arms"][a]["archive_has_intermediate"] for s in seeds),
        "target_hit": sum(s["arms"][a]["target_hit"] for s in seeds),
        "distance_to_intermediate_mean": statistics.mean(
            0.0 if s["arms"][a]["selected_has_intermediate"] else 1.0 for s in seeds),
        "seeds": len(seeds),
    } for a in ARMS}

    mix_counts = {}
    bd_mix_counts = {}
    for a in ARMS:
        rows = [e for e in evals if e["arm"] == a]
        mix_counts[a] = sum(1 for e in rows if e["program"][0] == "mix")
        bd_mix_counts[a] = sum(1 for e in rows if e["program"][0] == "mix"
                               and {json.dumps(e["program"][1]), json.dumps(e["program"][2])} ==
                               {json.dumps(["base", "breadth"]), json.dumps(["base", "depth"])})
    generic_mix_per_seed = [sum(1 for e in evals if e["arm"] == "GENERIC" and e["seed_index"] == s
                                and e["program"][0] == "mix") for s in range(len(seeds))]

    prim = gate(stats["contrasts"]["GENERIC_MINUS_NO_NOVELTY"])
    fixed = gate(stats["contrasts"]["GENERIC_MINUS_FIXED_MIX"])
    canonical_verdict = "PASS" if (prim["verdict"] == "PASS" and fixed["verdict"] == "PASS") else "NULL"
    if not (prim["mde80_gate_pass"] and fixed["mde80_gate_pass"]):
        canonical_verdict = "NULL"

    result = {
        "schema": "cain42.ksr51.curriculum_free.result.v1",
        "mission": "KSR-51",
        "title": "Curriculum-free search for the intermediate action mix",
        "status_line": STATUS_LINE,
        "verdict": prim["verdict"],
        "verdict_canonical_prereg": canonical_verdict,
        "prereg": {
            "canonical_file": prereg_manifest["canonical_prereg"]["file"],
            "canonical_sha256": prereg_manifest["canonical_prereg"]["sha256"],
            "operationalization_file": prereg_manifest["operationalization"]["file"],
            "operationalization_sha256": prereg_manifest["operationalization"]["sha256"],
        },
        "primary_gate": {
            "contrast": "GENERIC - NO_NOVELTY",
            "sesoi": SESOI,
            **prim,
        },
        "canonical_prereg_decision": {
            "rule": "GENERIC must beat NO_NOVELTY and FIXED_MIX with CI > 0 and MDE80 <= 0.05",
            "generic_minus_no_novelty": prim,
            "generic_minus_fixed_mix": fixed,
            "verdict": canonical_verdict,
        },
        "arm_means": {"held_out_score": arm_score, "held_out_regret": arm_regret},
        "recovery": recovery,
        "mechanism": {
            "generic_mix_evaluations_total": mix_counts["GENERIC"],
            "no_novelty_mix_evaluations_total": mix_counts["NO_NOVELTY"],
            "generic_bd_mix_evaluations_total": bd_mix_counts["GENERIC"],
            "no_novelty_bd_mix_evaluations_total": bd_mix_counts["NO_NOVELTY"],
            "generic_mix_evaluations_per_seed_min": min(generic_mix_per_seed),
            "generic_mix_evaluations_per_seed_max": max(generic_mix_per_seed),
            "eig_max_bits_per_bernoulli_draw": 0.08170416594551044,
            "eig_weighted_max": 0.25 * 0.08170416594551044,
            "reading": "Both search arms collapsed to max(base, base) (kind-E 0.55). "
                       "The declared EIG in bits is at most 0.0817 per draw and contributes "
                       "at most 0.0204 after the 0.25 weight; the unobserved mix family is "
                       "predicted at the global archive mean, which the max-family evaluations "
                       "pull upward. The max family therefore stays ahead of the mix family, "
                       "and mix(breadth, depth) is never evaluated by either search arm.",
        },
        "secondary": {
            k: {"mean_diff": v["mean_diff"], "ci95": v["ci95"], "mde80": v["mde80"],
                "p": v["p"], "status": v["status"]}
            for k, v in stats["contrasts"].items()
        },
        "not_claimed": ["AGI", "established RSI", "Level E", "open-ended generality",
                        "new primitive", "external reproduction"],
        "new_primitive_subclaim": "NOT TESTED in this execution; remains open.",
        "external_reproduction": "NONE",
        "model_calls": 0,
        "limits": [
            "constructed reward world (KSR-57/58 action grammar)",
            "one declared generic acquisition, frozen before the run",
            "EIG measured in bits with a 0.25 weight; the term is small by construction",
            "the generic search did not explore the mix family enough to reach the intermediate",
            "no external reproduction; no independent researcher",
        ],
    }
    (OUT / "KSR51_RESULT.json").write_text(json.dumps(result, indent=1))

    gates = {
        "schema": "cain42.ksr51.curriculum_free.gates.v1",
        "status_line": STATUS_LINE,
        "prereg_sha256": prereg_manifest["operationalization"]["sha256"],
        "canonical_prereg_sha256": prereg_manifest["canonical_prereg"]["sha256"],
        "salt_commitment_sha256": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())[
            "commitment_sha256_of_canonical_salts_json"],
        "primary": {
            "contrast": "GENERIC - NO_NOVELTY",
            "sesoi": SESOI,
            **prim,
        },
        "canonical": {
            "rule": "generic must beat no-novelty and fixed mix; CI > 0; MDE80 <= 0.05",
            "generic_minus_no_novelty": prim,
            "generic_minus_fixed_mix": fixed,
            "verdict": canonical_verdict,
        },
        "secondary": result["secondary"],
        "recovery": recovery,
        "mechanism": result["mechanism"],
        "not_claimed": result["not_claimed"],
        "external_reproduction": "NONE",
        "model_calls": 0,
    }
    (OUT / "gates.json").write_text(json.dumps(gates, indent=1))

    md = f"""# KSR-51 — Curriculum-free search: **NULL**

**Status: {STATUS_LINE}**

## Verdict

The declared generic novelty / expected-information-gain search did **not** recover the
intermediate action mix without a preserve instruction.

| Primary contrast | Mean diff | 95% CI | MDE80 | Verdict |
|---|---:|---|---:|---|
| GENERIC − NO_NOVELTY | {prim['mean_diff']:+.6f} | [{prim['ci95'][0]:+.6f}, {prim['ci95'][1]:+.6f}] | {prim['mde80']:.6f} | **{prim['verdict']}** |

The MDE80 gate passes ({prim['mde80']:.6f} ≤ 0.05), so this is a powered, informative
null for the declared search, not an underpowered miss. The effect is far below the
SESOI of 0.05 and the CI includes zero.

Under the stronger canonical prereg rule (beat **both** no-novelty and fixed mix with
CI > 0 and MDE80 ≤ 0.05), the verdict is also **{canonical_verdict}**: GENERIC − FIXED_MIX is
{result['canonical_prereg_decision']['generic_minus_fixed_mix']['mean_diff']:+.6f}
(CI [{result['canonical_prereg_decision']['generic_minus_fixed_mix']['ci95'][0]:+.6f},
{result['canonical_prereg_decision']['generic_minus_fixed_mix']['ci95'][1]:+.6f}]).

## Held-out performance

| Arm | Held-out score | Held-out regret | Intermediate in selected | Intermediate evaluated | Target hit |
|---|---:|---:|---:|---:|---:|
"""
    for a in ARMS:
        r = recovery[a]
        md += (f"| {a} | {arm_score[a]:.6f} | {arm_regret[a]:.6f} | "
               f"{r['intermediate_in_selected']}/24 | {r['intermediate_evaluated']}/24 | "
               f"{r['target_hit']}/24 |\n")
    md += f"""
`GENERIC` and `FIXED_MIX` are exactly tied on held-out score. Both selected a
`max(base, base)` program, which scores 0.55 on kind E; the identity of the two bases
does not change the held-out score in this world. `NO_NOVELTY` did the same.

## Why the generic search failed

- Neither search arm ever evaluated `mix(breadth, depth, 0.5)`
  (GENERIC: {bd_mix_counts['GENERIC']}, NO_NOVELTY: {bd_mix_counts['NO_NOVELTY']} evaluations
  of that intermediate across 24 seeds).
- GENERIC evaluated {mix_counts['GENERIC']} mix programs in total
  (min {min(generic_mix_per_seed)}, max {max(generic_mix_per_seed)} per seed);
  NO_NOVELTY evaluated {mix_counts['NO_NOVELTY']}. Neither retained the specific
  intermediate long enough to expand it.
- The EIG term is measured in bits. A Beta(1,1) Bernoulli draw carries at most
  {result['mechanism']['eig_max_bits_per_bernoulli_draw']:.4f} bits, so the 0.25-weighted
  EIG contribution is at most {result['mechanism']['eig_weighted_max']:.4f}. The novelty
  term peaks at 0.25. That was not enough to overcome the reward gap between the
  unobserved mix family (predicted at the global archive mean) and the already-observed
  max family (0.55).
- **Random exploration did better on this world**: RANDOM_MIX sampled the nested target
  in {recovery['RANDOM_MIX']['target_hit']}/24 seeds and selected the intermediate in
  {recovery['RANDOM_MIX']['intermediate_in_selected']}/24, giving a higher mean
  ({arm_score['RANDOM_MIX']:.6f}) with much larger variance. This is a caution about the
  declared acquisition, not evidence that generic search cannot work.

## What this does and does not establish

**Does:** the specific generic acquisition frozen for this execution — novelty + a
bit-scale Beta-Bernoulli EIG + family-mean prediction, with 48 matched dev evaluations —
does not recover the intermediate and does not beat matched no-novelty or fixed controls.
The KSR-57 preserve-curriculum success is not reproduced by this curriculum-free search.

**Does not:** establish that *all* curriculum-free search fails. KSR-58's separate
novelty-beam run found the target 12/12 under a different, less strict protocol. The broad
claim "any prior success depended on the preserve curriculum" is therefore **not**
established; what is established is that this declared generic search did not.

## Integrity

- Canonical prereg SHA-256: `{prereg_manifest['canonical_prereg']['sha256']}`
- Pre-run operationalization SHA-256: `{prereg_manifest['operationalization']['sha256']}`
- Salt commitment: `{gates['salt_commitment_sha256']}`
- Verifier: `python3 artifacts/ksr51_curriculum_free/verify_offline.py`
- No seal, no external reproduction, 0 model calls. Negative result preserved.
"""
    (OUT / "KSR51_RESULT.md").write_text(md)

    repro = f"""# Reproduce KSR-51 curriculum-free search

Status: {STATUS_LINE}

## Files

- `KSR51_CURRICULUM_FREE_PREREG_CANONICAL.json` — binding upstream prereg
  (SHA-256 `{prereg_manifest['canonical_prereg']['sha256']}`).
- `KSR51_CURRICULUM_FREE_PREREG.json` — pre-run operationalization
  (SHA-256 `{prereg_manifest['operationalization']['sha256']}`).
- `salts.json`, `SALTS_COMMITMENT.json` — revealed salts and their pre-run commitment.
- `raw_evaluations.jsonl` — one line per candidate evaluation (24 seeds × 4 arms × 48).
- `raw_seed_summary.jsonl` — one line per seed, all arms and held-out vectors.
- `paired_stats.json`, `gates.json`, `KSR51_RESULT.json` — analyses.
- `manifest.json`, `merkle_tree.json`, `merkle_root.txt` — integrity.

## Verify (offline, standard library only)

```bash
cd /root/cain-studio-platform
python3 artifacts/ksr51_curriculum_free/verify_offline.py
```

Expected: `VERIFICATION PASSED: ... checks`, exit code 0.

## Rebuild from scratch

The only stochastic inputs are the frozen salts. The reward noise is a deterministic
function of `(kind, mid, canonical_program)`; no OS randomness is used after the salts
are revealed. Python 3.14 was used.

```bash
cd /root/cain-studio-platform
# The salts are already revealed in salts.json; the commitment is checked by the verifier.
python3 scripts/ksr51_curriculum_free/run.py
python3 scripts/ksr51_curriculum_free/finalize.py
python3 artifacts/ksr51_curriculum_free/verify_offline.py
```

`run.py` is deterministic given `salts.json`. It overwrites the raw JSONL, paired stats
and run metadata; `finalize.py` rewrites the result, gates, docs, manifest and Merkle
root. Re-running must reproduce the same Merkle root. The sealed evaluation salt is
passed only to the held-out scorer; no search or selection function receives it.

## Design summary

- 24 seeds; 48 dev candidate evaluations per arm per seed; 60 dev examples; 50 held-out
  examples per kind (A–E).
- Arms: GENERIC (predicted family reward + 0.25 novelty + 0.25 EIG), NO_NOVELTY
  (predicted family reward only), FIXED_MIX (all depth-0/1 programs, best on dev),
  RANDOM_MIX (48 uniform samples from depth ≤ 2, best on dev).
- Primary: paired per seed, GENERIC − NO_NOVELTY on held-out score; SESOI 0.05;
  MDE80 gate first; PASS iff effect ≥ 0.05, CI lower > 0, MDE80 ≤ 0.05.
- Sealed salt: held-out only, never used for selection.

## Negative result

Preserved as-is. Do not delete or relabel. No pass is claimed.
"""
    (OUT / "REPRODUCE.md").write_text(repro)

    names = [
        "KSR51_CURRICULUM_FREE_PREREG.json",
        "KSR51_CURRICULUM_FREE_PREREG_CANONICAL.json",
        "PREREG_SHA256.txt", "PREREG_MANIFEST.json",
        "SALTS_COMMITMENT.json", "salts.json",
        "raw_evaluations.jsonl", "raw_seed_summary.jsonl",
        "paired_stats.json", "gates.json", "run_metadata.json",
        "KSR51_RESULT.json", "KSR51_RESULT.md", "REPRODUCE.md",
        "CORRECTIONS.md", "verify_offline.py",
        "scripts/ksr51_curriculum_free/run.py",
        "scripts/ksr51_curriculum_free/finalize.py",
    ]
    manifest = {
        "schema": "cain42.ksr51.curriculum_free.manifest.v1",
        "status_line": STATUS_LINE,
        "canonical_prereg_sha256": prereg_manifest["canonical_prereg"]["sha256"],
        "operationalization_sha256": prereg_manifest["operationalization"]["sha256"],
        "salt_commitment_sha256": gates["salt_commitment_sha256"],
        "files": {},
    }
    for n in names:
        p = ROOT / n if n.startswith("scripts/") else OUT / n
        if p.exists():
            manifest["files"][n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    leaves = sorted([v["sha256"] for v in manifest["files"].values()] + [sha(OUT / "manifest.json")])
    tree = merkle(leaves)
    (OUT / "merkle_tree.json").write_text(json.dumps({
        "schema": "cain42.ksr51.curriculum_free.merkle.v1",
        "leaf_definition": "sha256(file bytes), sorted lexicographically; includes manifest.json",
        "levels": tree, "root": tree[-1][0]}, indent=1))
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")
    print(json.dumps({"verdict": prim["verdict"], "canonical": canonical_verdict,
                      "mean_diff": prim["mean_diff"], "mde80": prim["mde80"],
                      "merkle_root": tree[-1][0]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
