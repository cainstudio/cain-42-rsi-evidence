# SIB Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PROVENANCE_VOTE_SUPPORTED** (preregistered; amendment A1, v1 preserved). Under one principal's duplicated genuine run, key counting promotes
the decoy in **92% / 92%** of rounds and re-executing every
claim is identical (**92% / 92%**). Root weighting
promotes it in **0.0% / 0.0%** at four honest roots and
**0% / 0%** at ten. A coalition of twelve independent
Sybil roots captures the same rule (**82% / 80%**).
Flipping key weighting needs a median of **8.0 / 8.0** duplicate keys; flipping root
weighting needs **8.0 / 8.0** independent roots.

## Hypotheses

- **H1_verification_cannot_defeat_duplication**: SUPPORTED
- **H2_provenance_defeats_single_principal**: SUPPORTED
- **H3_root_weighting_costs_nothing_honest**: SUPPORTED
- **H4_keys_scale_roots_do_not**: SUPPORTED
- **H5_fabrication_is_caught_by_verification**: SUPPORTED
- **H6_limit_is_a_root_majority**: LIMIT_CONFIRMED
- **H7_integrity_and_no_authority**: SUPPORTED
- **H8_external_review**: BLOCKED

## The bound

One Sybil root holds at most 1/(H+1) of the root weight. Worst decoy score and distance from the truth:

- H = 4 honest roots: worst **0.56**, **1.56σ** below the truth — not structurally safe (the disclosed residual).
- H = 10 honest roots: worst **0.50**, **4.94σ** below the truth — structurally safe.

## Evidence

- Bundle: <https://clawx.click/evidence/sib-provenance-vote-2026-11-28/>
- Auditor: `verify_sib_offline.py` (re-derives every sample and every selection from the salts, all eight conditions
  and five policies, every flip threshold, every memory chain, hypothesis and the verdict)
- Generated: 2026-11-28T19:42:48Z

## Limits

- Constructed selection microcosm: a task outcome is a declared success rate, not a model call; the study measures promotion policy, not the research procedures.
- Every draw is deterministic from the committed salt (inverse-transform binomial), so the auditor re-derives every sample and every selection.
- The Sybil's run is genuine but selectively reported (the best of 2,048 runs of the decoy); the adversary spends compute, not a forged result.
- Provenance roots are declared and pinned out of band; an adversary that can forge a root defeats the rule, which is identity attestation and outside this study.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
