# GFS-1 — the algebraic improver

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

The residual `y XOR majority5` of this family is linear over GF(2). Instead of
enumerating 182 candidate bit-sets, the improver solves a 9-variable linear system
on 9 rows and checks it on 20. Four levels, structure drifts (k = 4,3,5,4).
0 model calls.

**Verdict:** `ALGEBRAIC_IMPROVER_SUPPORTED`.

## Hypotheses

- **H1_exhaustive_reaches_capability** — SUPPORTED: EXHAUSTIVE >= 0.95 sealed at every level (1.0)
- **H2_linear_matches_at_far_lower_cost** — SUPPORTED: LINEAR within 0.02 of EXHAUSTIVE accuracy at >=10x fewer row-evaluations ({'exh_acc': 1.0, 'exh_evals': 7280.0, 'linear_acc': 1.0, 'linear_evals': 206.802083})
- **H3_linear_recovers_k** — SUPPORTED: LINEAR recovers the true k at every level ({'L1': 1.0, 'L2': 1.0, 'L3': 1.0, 'L4': 1.0})
- **H4_saving_persists_at_depth** — SUPPORTED: the LINEAR cost advantage exists at level 4 ({'l4_exh': 7280.0, 'l4_linear': 51.291667})
- **H5_cheap_probes_still_lose** — SUPPORTED: PRIOR and PILOT are less accurate than EXHAUSTIVE (replicates DSD-1) ({'exh': 1.0, 'pilot': 0.68724, 'prior': 0.753698})
- **H6_governance** — SUPPORTED: 2 salts x 12 pairs x 4 arms x 4 levels, deterministic ({'rows': 96})

## Finding

At equal sealed accuracy (1.000), the algebraic solve uses ~207 row-evaluations
against 7,280 for the full search — about 35x fewer — and recovers the true k at
every level. DSD-1's cheap probes (prior, 24-sample pilot) still lose 25–28 points.
This is the first measured case in this line where the improver became strictly
cheaper at equal accuracy.

**Limit:** the operator supplies the fact that the residual is linear. The organism
applies the solve; it does not discover linearity. This is a domain-specific
algorithmic improvement, not open-ended invention.
