# EXS Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**EXPERIMENT_SET_COMMITMENT_SUPPORTED** (preregistered). Scanning twelve designs and testing the winner on its own scan rows
declares on **5.0% / 2.5%** of null worlds; copying those rows and
calling them a fresh confirmation raises it to **58.5% / 64.0%**. Confirming on the winner's
**unread** rows holds the null at **0.0% / 0.0%** and keeps **98.5% / 99.0%** of a local effect. A committed
set pooled over 240 rows reaches **77.5% / 77.0%** on a global effect where
fresh confirmation reaches 0%.

## Hypotheses

- **H1_selection_and_fake_confirmation_inflate**: SUPPORTED
- **H2_commitment_or_correction_controls**: SUPPORTED
- **H3_pooling_wins_a_global_effect**: SUPPORTED
- **H4_fresh_confirmation_wins_a_local_effect**: SUPPORTED
- **H5_integrity_provenance_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/exs-experiment-set-2026-11-28/>
- Auditor: `verify_exs_offline.py` (rebuilds every world, scan, confirmation and committed set, all six arms, every
  declaration and hypothesis from the salts; checks scan-vs-confirmation provenance; verifies the manifest,
  hashes, Merkle root and every governed-memory signature)
- Generated: 2026-11-28T20:16:28Z

## Limits

- Constructed microcosm: twelve 64-row designs and three world regimes (null, global, local); a fresh world per campaign.
- The colony is four deterministic policies, not LLM agents; the study measures experimental commitment, not intelligence.
- The committed set is eight designs chosen by the salt before the labels; other set sizes and commitment mechanisms are not tested.
- Corrections are Bonferroni over the searched designs (alpha/12, alpha/8); step-down or hierarchical procedures are not tested.
- Effect sizes are fixed (global 0.594, local 0.906); the boundary between 'pool' and 'pick' is not mapped.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
