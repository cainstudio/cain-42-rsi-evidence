# Reproduce KSR-51 curriculum-free search

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## Files

- `KSR51_CURRICULUM_FREE_PREREG_CANONICAL.json` — binding upstream prereg
  (SHA-256 `62331be9939df9f24e9eb5aa50b8480d1691d80006a2b8dc5dded01e825be8f8`).
- `KSR51_CURRICULUM_FREE_PREREG.json` — pre-run operationalization
  (SHA-256 `80f90a99a3b5e0ec3075d07327b2d70f59b742cfb152e53f744eb1e51646dab1`).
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
