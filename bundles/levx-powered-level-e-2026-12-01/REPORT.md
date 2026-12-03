# LEVX-1 — the first POWERED Level-E test

**Verdict: `LEVEL_E_NOT_SUPPORTED_AT_MATERIALITY`.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

## Question

At the n required for 80% power, does a six-generation research process produce better
successors than its compute-matched control? The prior eight Level-E attempts used n≈24–720
against an observed between-campaign SD≈0.8; none could decide a 10-point effect.

## Design

- 12 fresh lineages (salts) × 175 sealed families = **2,100 paired units** × 6 generations.
- 6 matched arms: frozen, random, compute-matched exhaustive, guided, recursive, depth-random.
- Meta-budget fixed at 256 development evaluations per arm per generation; selection on dev only.
- Sealed families never used for selection. Fresh salts, committed before the run.
- Pilot (2 non-sealed salts, 24 families) set the power calculation; no design change after freeze.
- The December engine (`cain.level_e9`) is imported unchanged; its hashes are bound in the freeze.

## Result (SESOI 0.10)

| contrast | mean | 95% CI | MDE80 | Holm p | outcome |
|---|---|---|---|---|---|
| H1 E_RECURSIVE − C_MATCHED | +0.0581 | [+0.0300, +0.0862] | 0.0401 | 1.00e-04 | SIGNIFICANT_BELOW_SESOI |
| H2 E_RECURSIVE − B_RANDOM | -0.0198 | [-0.0482, +0.0087] | 0.0407 | 1.00e+00 | INFORMATIVE_NULL |
| H3 cumulative gen5 − gen0 | +0.7176 | [+0.6711, +0.7641] | 0.0664 | 1.16e-200 | CONFIRMED |
| H4 compounding gen5 − gen2 | -0.0152 | [-0.0494, +0.0189] | 0.0488 | 1.00e+00 | INFORMATIVE_NULL |
| H5 retention on shift | -0.3295 | [-0.3825, -0.2766] | 0.0757 | 1.00e+00 | NEGATIVE |
| H6 E_RECURSIVE − F_DEPTH | +0.0707 | [+0.0372, +0.1042] | 0.0478 | 8.64e-05 | SIGNIFICANT_BELOW_SESOI |

**H1, the Level-E gate, is not met.** E_RECURSIVE beats its compute-matched control by
**+0.0581** (CI excludes 0, p_holm=1.0e-04),
which is real but **below the 0.10 materiality margin**. It does **not** beat random
(-0.0198), and it does **not** compound
(gen5−gen2 -0.0152). On the shifted family E retains
**less** than the frozen baseline (A−E -0.3295).

The cumulative gain over frozen (+0.7176) is inheritance,
not recursive improvement: the same arm at generation 0 already carries the inherited capability.

## What this settles

- The prior null is **not** a pure power failure: at 2,100 paired units the process advantage is
  ~0.058, and the CI upper bound (0.086) is below the 0.10 SESOI. A 10-point recursive gain is
  ruled out for this design.
- The pilot's +0.260 was an optimistic small-sample estimate; the sealed effect is 4.5× smaller.
- The pilot's required n (485 for 0.10) was correct in kind, but the effect size was not.

## Limits

- constructed 40-configuration microcosm; not a real benchmark or customer workload
- deterministic engine, not LLM agents; 0 model calls, $0
- the 64-system space and the ranker grammar are operator-declared
- the shifted family is a designed distribution shift, not a new domain
- record-level verification; the engine source is withheld
- 12 lineages on one host; no external reviewer, no independent reproduction
