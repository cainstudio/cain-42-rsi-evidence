# EVS Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PRE_COMMITTED_EVALUATION_SUPPORTED** (preregistered). The adaptive arms overclaim 0.080199 / 0.08887; the
committed arms overclaim 0.010701 / -0.002941. SAME and SPLIT are identical in both
conditions. The residual after commitment is the selector's winner's curse.

## Hypotheses

- **H1_adaptive_evaluation_overclaims**: SUPPORTED
- **H2_role_separation_changes_nothing_alone**: SUPPORTED
- **H3_precommitment_removes_the_inflation**: SUPPORTED
- **H4_protocol_not_identity**: SUPPORTED
- **H5_integrity_and_commitment_ordering**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e468-evs-evaluation-commitment-2026-11-28/>
- Auditor: `verify_evs_offline.py` (re-derives the pilot, the selection, all five blocks, every arm, every aggregate and
  hypothesis, the commitment ordering and every signed memory entry)
- Generated: 2026-11-28T20:20:12Z

## Limits

- Constructed 60-candidate Bernoulli microcosm; deterministic draws from the committed salt, not a field study.
- The evaluator may choose among five 40-row blocks; real analysts have many more degrees of freedom, only one is modelled.
- Role separation is modelled as an identity label over the same arithmetic; a truly independent organisation is out of scope.
- Pre-commitment is modelled as a signed block choice before the pilot; a leaked commitment is out of scope.
- Two salts × five arms on one host; the auditor re-derives every candidate, block and decision from the salt.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
