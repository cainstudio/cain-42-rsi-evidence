# ESR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**ESCROW_LIFECYCLE_SUPPORTED** (preregistered). Overclaim at generation 11 (claimed minus exact accuracy):
REUSE **+0.108 / +0.130**, ROTATE **+0.126 / +0.117**,
ACCUMULATE **+0.028 / +0.022**, CONFIRM_REUSE **+0.128 / +0.125**,
CONFIRM_STOP **+0.024 / +0.039**. True accuracy of the carried rule:
ACCUMULATE **0.809 / 0.807**, CONFIRM_STOP **0.802 / 0.790**,
oracle **0.821 / 0.819**.

## Hypotheses

- **H1_a_single_exam_stays_biased**: SUPPORTED
- **H2_accumulation_fixes_selection**: SUPPORTED
- **H3_fresh_confirmation_is_honest**: SUPPORTED
- **H4_reusing_exhausted_escrow_rebiases**: SUPPORTED
- **H5_stopping_beats_reusing**: SUPPORTED
- **H6_integrity_escrow_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e467-esr-escrow-lifecycle-2026-11-28/>
- Auditor: `verify_esr_offline.py` (rebuilds the truth, candidates, blocks and escrow sets, all seven arms over
  2 salts × 12 worlds × 12 generations, every exam score, promotion, carry, overclaim and
  hypothesis; verifies the signed manifest, file hashes/Merkle, salt commitments, the published
  worlds/partition, every memory chain and signature, and the exhaustion probe)
- Generated: 2026-11-28T20:02:08Z

## Limits

- Constructed microcosm: forty 3-term DNF candidates over eleven boolean features; the endpoint is exact accuracy on all 2048 rows.
- Agents only see the rows they query; the study simulates query access, not a live oracle.
- Candidate support regions and inside/outside flip rates are designed, not discovered.
- The escrow is eight fixed 80-row sets; other escrow sizes and schedules are not tested.
- The confirmation schedule is one fixed 30/3/80 per generation; accumulation is a plain running mean.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
