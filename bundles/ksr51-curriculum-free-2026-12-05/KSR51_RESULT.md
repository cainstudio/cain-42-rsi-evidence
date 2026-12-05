# KSR-51 — Curriculum-free search: **NULL**

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

The declared generic novelty / expected-information-gain search did **not** recover the
intermediate action mix without a preserve instruction.

| Primary contrast | Mean diff | 95% CI | MDE80 | Verdict |
|---|---:|---|---:|---|
| GENERIC − NO_NOVELTY | +0.000094 | [-0.000037, +0.000225] | 0.000185 | **NULL** |

The MDE80 gate passes (0.000185 ≤ 0.05), so this is a powered, informative
null for the declared search, not an underpowered miss. The effect is far below the
SESOI of 0.05 and the CI includes zero.

Under the stronger canonical prereg rule (beat **both** no-novelty and fixed mix with
CI > 0 and MDE80 ≤ 0.05), the verdict is also **NULL**: GENERIC − FIXED_MIX is
+0.000000
(CI [+0.000000,
+0.000000]).

## Held-out performance

| Arm | Held-out score | Held-out regret | Intermediate in selected | Intermediate evaluated | Target hit |
|---|---:|---:|---:|---:|---:|
| GENERIC | 0.720115 | 0.279885 | 0/24 | 0/24 | 0/24 |
| NO_NOVELTY | 0.720021 | 0.279979 | 0/24 | 0/24 | 0/24 |
| FIXED_MIX | 0.720115 | 0.279885 | 0/24 | 24/24 | 0/24 |
| RANDOM_MIX | 0.729591 | 0.270409 | 9/24 | 17/24 | 1/24 |

`GENERIC` and `FIXED_MIX` are exactly tied on held-out score. Both selected a
`max(base, base)` program, which scores 0.55 on kind E; the identity of the two bases
does not change the held-out score in this world. `NO_NOVELTY` did the same.

## Why the generic search failed

- Neither search arm ever evaluated `mix(breadth, depth, 0.5)`
  (GENERIC: 0, NO_NOVELTY: 0 evaluations
  of that intermediate across 24 seeds).
- GENERIC evaluated 24 mix programs in total
  (min 1, max 1 per seed);
  NO_NOVELTY evaluated 0. Neither retained the specific
  intermediate long enough to expand it.
- The EIG term is measured in bits. A Beta(1,1) Bernoulli draw carries at most
  0.0817 bits, so the 0.25-weighted
  EIG contribution is at most 0.0204. The novelty
  term peaks at 0.25. That was not enough to overcome the reward gap between the
  unobserved mix family (predicted at the global archive mean) and the already-observed
  max family (0.55).
- **Random exploration did better on this world**: RANDOM_MIX sampled the nested target
  in 1/24 seeds and selected the intermediate in
  9/24, giving a higher mean
  (0.729591) with much larger variance. This is a caution about the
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

- Canonical prereg SHA-256: `62331be9939df9f24e9eb5aa50b8480d1691d80006a2b8dc5dded01e825be8f8`
- Pre-run operationalization SHA-256: `80f90a99a3b5e0ec3075d07327b2d70f59b742cfb152e53f744eb1e51646dab1`
- Salt commitment: `6e79ad2040d37b16380a8fa482f25566514f7b219efd9b473956a54fcdd74b9d`
- Verifier: `python3 artifacts/ksr51_curriculum_free/verify_offline.py`
- No seal, no external reproduction, 0 model calls. Negative result preserved.
