# LEVEL-E-9 — Autonomous discovery of the research system (six generations)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: PARTIAL** (primary Level-E gate NOT met)

## Result

The research process learns once (+0.463 from its cold start) and beats a frozen baseline (+0.633), and the learned ranker adds +0.171 over depth-random. But at exactly equal meta-compute it does not beat exhaustive search (+0.0417, p=0.086, below SESOI 0.10) or a random policy (-0.055), it does not compound (generation 5 is -0.151 below generation 2), and it transfers negatively (-0.213). Level E is NOT SUPPORTED by this experiment.

| Hypothesis | Mean Δ | 95% CI | MDE80 | p | Supported |
|---|---|---|---|---|---|
| H1_E_gt_A_frozen | +0.633 | [+0.549, +0.718] | 0.121 | 5.2e-49 | YES |
| H2_E_gt_C_compute_matched | +0.042 | [-0.018, +0.101] | 0.085 | 0.086 | NO |
| H3_E_gt_B_random | -0.055 | [-0.111, +0.001] | 0.080 | 0.97 | NO |
| H4_E_gen6_gt_gen2_recursive | -0.151 | [-0.200, -0.103] | 0.069 | 1 | NO |
| H5_E_no_negative_transfer | -0.213 | [-0.303, -0.123] | 0.128 | 1 | NO |
| H6_E_gen6_gt_gen0_total | +0.463 | [+0.395, +0.530] | 0.096 | 7.7e-42 | YES |
| H7_E_gt_F_depth_random | +0.171 | [+0.122, +0.220] | 0.070 | 3.8e-12 | YES |

## Generation yield (sealed, mean over 720 campaigns)

| arm | g0 | g1 | g2 | g3 | g4 | g5 |
|---|---|---|---|---|---|---|
| A_FROZEN | 0.079 | 0.091 | 0.097 | 0.173 | 0.093 | 0.155 |
| B_RANDOM | 0.921 | 0.619 | 0.751 | 0.824 | 0.719 | 0.843 |
| C_MATCHED | 0.817 | 0.783 | 0.414 | 0.861 | 0.630 | 0.747 |
| D_GUIDED | 0.338 | 0.842 | 0.927 | 0.832 | 0.820 | 0.787 |
| E_RECURSIVE | 0.338 | 0.842 | 0.927 | 0.789 | 0.798 | 0.788 |
| F_DEPTH_RANDOM | 0.669 | 0.805 | 0.763 | 0.727 | 0.651 | 0.617 |

## Attribution

- E − C (compute-matched exhaustive, 64 systems × 4 dev families): **+0.0417** (n.s.; below SESOI 0.10)
- F (same two-stage depth, random candidates) − C: **-0.1292**
- E − F: **+0.1708** — the learned ranker matters, but only enough to recover the depth-random deficit.
- B (16 random systems × 16 dev families) − A: **+0.6882**

The gain over the frozen baseline is **adaptive depth plus a learned ranker**, not recursive self-improvement. The process peaks at generation 2
and then regresses; the later generations do not discover better systems.

## Adversarial audit

- Compute: every campaign spent exactly **480** evaluations; every arm spent exactly **256** development evaluations per generation. PASS.
- Null calibration (96 all-null worlds): A **-1.495**, C **-0.221**, E **-0.117** utility — E promotes fewer false programmes than C and far fewer than A. PASS.
- Label permutation: E−C advantage under permuted labels **+0.0542** vs observed **+0.0604**; the observed gain disappears when labels are permuted (the real E−C full-set effect is already only +0.042). PASS.
- Determinism: 144 re-evaluations, 0 mismatches. PASS.
- Saturation: baseline **0.155**, E **0.788**, oracle **0.833 / 0.964** (max 3) — real headroom; no ceiling claim.

## Deviations (all pre-seal)

D1: `fresh` systems that promoted fewer than top-k spent <480 evaluations → confirm the full shortlist.
D2: integer allocation remainders left budget unspent → `_spread` distributes the exact remainder.
D3: confirmation evaluations were omitted from the `evals` counter → counted; utilities bit-identical (0 differences across 56,160 rows).

The unequal-spend v2 run produced an apparent E−C gain of **+0.43**; with exact equal spend it is **+0.042**. That is the single most important
methodological finding of this study: a large "meta-discovery" gain was a compute-accounting artefact.

## Limits

- constructed research microcosm; not a customer or real-world workload
- the 64-system space and the cold-start design are operator-declared; the winning system is not supplied, but the space is
- deterministic agents, not LLM agents; 0 model calls, $0 API
- record-level verification; the engine source is withheld and not re-executed by the public verifier
- two salts on one host; not an independent reviewer or organisation
- the shifted family is a designed distribution shift, not a new domain
- equal meta-budget and equal per-campaign spend are audited, but wall-clock and energy are not equalised
- H4 and H5 are decisive negatives in this design; do not generalise them to all meta-learning

## Next falsifiable hypothesis

Recursive meta-selection regresses after generation 2 because each generation re-selects from a noisy dev estimate and the learner's model drifts; a frozen meta-policy (no further updates after validation) should retain generation-2 performance and beat an unconstrained recursive updater at equal compute.
