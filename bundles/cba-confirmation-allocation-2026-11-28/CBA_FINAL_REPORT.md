# CBA Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NOT_SUPPORTED** (preregistered). Overclaim by allocation: TOP1 **+0.004 / +0.005**,
TOP2 **+0.046 / +0.068**, TOP3 **+0.056 / +0.127**,
TOP4 **+0.142 / +0.129**, TOP6 **+0.198 / +0.137**,
TOP8 **+0.207 / +0.160**. True accuracy: TOP1 0.767 / 0.750,
TOP2 0.789 / 0.771, TOP3 0.803 / 0.764,
TOP6 0.756 / 0.780, TOP8 0.772 / 0.791, oracle
0.850 / 0.843.

## Hypotheses

- **H1_spreading_inflates_the_claim**: SUPPORTED
- **H2_concentration_is_honest**: NOT_SUPPORTED
- **H3_spreading_buys_no_capability**: NOT_SUPPORTED
- **H4_two_or_three_beats_one**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/cba-confirmation-allocation-2026-11-28/>
- Auditor: `verify_cba_offline.py` (rebuilds the truth, candidates and partition, all six allocations over 2 salts ×
  12 worlds, every selection/confirmation score and promotion, every hypothesis; verifies the signed
  manifest, file hashes/Merkle, salt commitments, every memory chain and signature)
- Generated: 2026-11-28T20:25:03Z

## Limits

- Constructed microcosm: forty 3-term DNF candidates over eight boolean features; endpoint is exact accuracy on all 256 rows.
- Agents only see the rows they query; the study simulates query access.
- The selection exam is fixed at 12 rows and the confirmation pool at 96 rows; other budgets are not tested.
- The six allocations are fixed top-k splits; adaptive allocation is not tested.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
