# KSR-51 corrections and process notes

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## 1. Canonical prereg located after the first execution

The binding upstream prereg `KSR51_CURRICULUM_FREE_PREREG.json` was committed in
`cainstudio/cain42-compounding-chain` at `7b6d7fa` (2026-12-05, before this
execution). Its SHA-256 is:

```
62331be9939df9f24e9eb5aa50b8480d1691d80006a2b8dc5dded01e825be8f8
```

It is preserved here as `KSR51_CURRICULUM_FREE_PREREG_CANONICAL.json`. The
operationalization that fixes the world, arms, hyperparameters and exact gate was
hashed and its salts committed before the run (SHA-256
`80f90a99a3b5e0ec3075d07327b2d70f59b742cfb152e53f744eb1e51646dab1`). It is consistent
with the canonical prereg. No outcome-dependent change was made to the design, seeds,
analyses or gate. The result is NULL under both the primary gate and the stronger
canonical rule.

## 2. Random-arm sampler bug (fixed before publication)

The first execution's `RANDOM_MIX` arm sampled 42 programs from the full depth-≤2 space
after the 6 bases had already been evaluated. On 7 of 24 seeds the sample re-drew one of
those bases, so the arm had fewer than 48 distinct candidates. This violated the frozen
"48 distinct candidates, without replacement" wording.

Fix: the arm now samples 42 programs from the depth-≤2 space with the 6 bases excluded,
yielding 6 bases + 42 distinct non-base programs = 48 distinct candidates. The same
frozen search salts and the same design were used. The `GENERIC` and `NO_NOVELTY` arms
are bit-identical before and after the fix, so the primary contrast is unchanged:

```
GENERIC - NO_NOVELTY = +0.0000939, CI [-0.0000370, +0.0002248], MDE80 0.0001852, NULL
```

Only the exploratory `RANDOM_MIX` secondary changed (nested target 4/24 before the fix,
1/24 after). Both executions were NULL. The first execution's raw files were overwritten
by the corrected run; no negative result was deleted or relabelled. The corrected run is
authoritative and the verifier now enforces distinct candidates for every arm.

## 3. EIG scale

The prereg specifies EIG in bits with a Beta(1,1) prior and weight 0.25. A single
Bernoulli draw from that prior carries at most 0.0817 bits, so the weighted EIG term is at
most 0.0204. This was not changed after seeing outcomes. It is disclosed as a limitation:
the declared EIG component is small by construction, and the observed failure is a
failure of this declared acquisition, not a proof that every generic search fails.

## 4. What is not claimed

- No AGI, established RSI, or Level E claim.
- No new-primitive claim; that sub-claim is NOT TESTED here and remains open.
- No external reproduction.
- No seal.
