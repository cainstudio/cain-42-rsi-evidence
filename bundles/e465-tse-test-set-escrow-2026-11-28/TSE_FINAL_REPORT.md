# TSE Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**TEST_SET_ESCROW_SUPPORTED** (preregistered). Mean exact accuracy of the promoted rule (of 1.000):
PROPOSER **0.710 / 0.755**, RANDOM **0.787 / 0.794**,
ESCROW **0.773 / 0.788**, ESCROW_CONFIRM **0.808 / 0.805**,
TRUST **0.661 / 0.671**, ORACLE **0.843 / 0.837**.
Overclaim (claimed minus exact) is **+0.290 / +0.245** for the agent-chosen
exam, **+0.126 / +0.147** for random sampling, **+0.178 / +0.170** for the
shared escrow, **+0.015 / +0.012** after confirmation, and **+0.329 / +0.319**
for the signed claim.

## Hypotheses

- **H1_agent_chosen_exam_inflates**: SUPPORTED
- **H2_unbiased_selection_still_overclaims**: SUPPORTED
- **H3_shared_escrow_still_overclaims**: SUPPORTED
- **H4_confirmation_certifies_the_score**: SUPPORTED
- **H5_confirmation_recovers_capability**: SUPPORTED
- **H6_signed_claim_is_not_evidence**: SUPPORTED
- **H7_integrity_escrow_and_no_authority**: SUPPORTED
- **H8_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e465-tse-test-set-escrow-2026-11-28/>
- Auditor: `verify_tse_offline.py` (rebuilds the truth, the forty candidates, the partition, all six arms over 2 salts
  x 12 worlds, every score and promotion, every hypothesis and the verdict; then verifies the signed
  manifest, file hashes, Merkle root, salt commitments, every exported memory chain and signature,
  and the escrow-substitution probe)
- Generated: 2026-11-28T19:18:36Z

## Limits

- Constructed microcosm: forty 3-term DNF candidates over eight boolean features; the endpoint is exact accuracy on all 256 rows.
- The agents do not run a live oracle: an agent's test rows are the only rows whose labels enter its score, and the study simulates that query access.
- Candidate support regions, inside/outside flip rates and the insider's target are designed, not discovered.
- The proposer's exam is modelled as sampling inside its own support subcube; other kinds of self-serving exam choice are not tested.
- The confirmation stage is one fixed schedule (12 selection rows, top 5, 96 fresh rows); other schedules and budgets are not tested.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
