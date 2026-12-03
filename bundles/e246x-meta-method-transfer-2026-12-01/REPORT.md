# E246-X — Level-E: autonomous discovery of the improvement of improvement

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

**Preregistered verdict: `LEVEL_E_NOT_SUPPORTED` (3 of 7 hypotheses).**

## The question

Can an organism discover, from its own measured meta-development outcomes, a map from a
**measurable feature** (start distance `f0`, pilot scale, roughness) to an **improvement
method** (step size x acceptance rule), transfer that map to a **held-out landscape family** it
never saw, at a **compute-matched** search budget — and does a **recursive proposal mechanism**
add over an equally funded random search?

## Sealed design

- 2 committed salts; 48 meta-dev instances/salt (near / mid / far start distances).
- 240 held-out instances/salt from a **held-out family** (`mixed`: per-instance distance mixture
  plus mild ruggedness) that no search arm reads.
- 48 independent search lineages/salt; the paired unit is a lineage, so search variance is inside
  the contrast. Equal search budget: **72 mapping sweeps**.
- Arms: A frozen method / B 72 random maps / C compute-matched exhaustive global method (12
  repeats/method) / D 6x12 random one-rule appends / E the same with a Thompson proposal prior
  learned from measured success.

## Sealed result (held-out capability, mean over 48 lineages)

| salt | A | B | C | D | E | oracle |
|---|---|---|---|---|---|---|
| salt1 | 0.2344 | 0.3847 | 0.3268 | 0.3503 | 0.3547 | 0.4447 |
| salt2 | 0.2756 | 0.4066 | 0.3533 | 0.3650 | 0.3729 | 0.4669 |

## Paired contrasts (E minus the arm), per lineage

| salt | E-C | E-B | E-D | E-A | E-C shifted |
|---|---|---|---|---|---|
| salt1 | +0.028 (INFORMATIVE_NULL) | -0.030 (NEGATIVE) | +0.004 (INFORMATIVE_NULL) | +0.120 (CONFIRMED) | -0.017 (NEGATIVE) |
| salt2 | +0.020 (INFORMATIVE_NULL) | -0.034 (NEGATIVE) | +0.008 (INFORMATIVE_NULL) | +0.097 (CONFIRMED) | -0.015 (NEGATIVE) |

## Hypotheses

- **H1_level_e_capability** — NOT SUPPORTED
- **H2_beats_random** — NOT SUPPORTED
- **H3_recursion_adds** — NOT SUPPORTED
- **H4_beats_frozen** — SUPPORTED
- **H5_no_negative_transfer** — SUPPORTED
- **H6_inner_compounding** — NOT SUPPORTED
- **H7_governance** — SUPPORTED

## What this means

The mapping is real: a discovered feature -> method map beats the frozen baseline by **+0.120 /
+0.097** and beats the compute-matched *global* method by **+0.028 / +0.020**. But that gain is
**below the preregistered SESOI of 0.05**, and — decisively — **random search at the same 72-sweep
budget beats the recursive proposal on both salts (E-B = -0.030 / -0.034)**. The recursive
proposal did not add over the equally funded guided search (E-D = +0.004 / +0.008).

**The improvement-of-improvement is not demonstrated.** This is an honest negative on the Level-E
gate, consistent with LVE-7, LVE-8 and the prior E246: at this search budget the MAP is learnable,
but the *recursion* is not better than random enumeration of the same declared rule space.

## Limits

- Constructed 8-D anisotropic quadratic microcosm; not a customer workload or external benchmark.
- The six methods, three features, six bands and two operators are declared infrastructure; the
  organism discovers the mapping, not the grammar. The designed regularity (best step depends on
  start distance) is what makes transfer possible at all.
- The held-out family is a fresh mixture distribution sharing the generator (near transfer).
- Search cost is mapping sweeps; the campaign table is precomputed and shared (common random
  numbers), so simulation cost is not part of the contrast.
- Two salts, one host, no external reviewer, no independent reproduction, no third-party audit.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
