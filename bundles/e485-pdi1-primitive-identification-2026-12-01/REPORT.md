# PDI-1 — ambiguity-aware primitive identification

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

The powered RL-2D replication (OMEGA-000001483) confirmed joint-fit scoring, but on the
original family it solved only 0.792 of worlds. This study tests the mechanism: with 32
rows several primitives are exactly consistent with the labels, and a first-index guess
is wrong about a fifth of the time. Buying fresh rows until exactly one primitive is
consistent identifies it exactly, at a bounded cost.

**Verdict:** `PRIMITIVE_DISAMBIGUATION_SUPPORTED`.

## Measured

| family | agreement32 | joint32 | joint64 | joint96 | disamb96 | random | oracle |
|---|---|---|---|---|---|---|---|
| F1 | 0.1667 | 0.7292 | 0.9896 | 1.0000 | 1.0000 | 0.0312 | 1.0000 |
| F2 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0365 | 1.0000 |
| F3 | 0.0677 | 0.3594 | 0.8438 | 0.9635 | 0.9635 | 0.0104 | 1.0000 |

F1 identification: joint32 **0.7292**, disamb96 **1.0000**.
Exactly consistent primitives on F1: **3.78** at 32 rows, **1.05** at 64, **1.00** at 96.
Mean rows used by disamb96: **43.0** (cap 96).

## Hypotheses

- **H1_repair_reaches_ceiling** — SUPPORTED: 1.0
- **H2_repair_beats_32row_guess** — SUPPORTED: {'ci95': [0.20780964022541537, 0.33385702644125126], 'mcnemar': 2.220446049250313e-16, 'mean': 0.2708333333333333, 'wins': 52}
- **H3_ambiguity_is_the_mechanism** — SUPPORTED: {'mean32': 3.78125, 'mean96': 1.0, 'true_consistent32': 1.0, 'unique96': 1.0}
- **H4_identification** — SUPPORTED: {'disamb': 1.0, 'joint32': 0.7291666666666666}
- **H5_bounded_cost** — SUPPORTED: {'disamb': 1.0, 'joint96': 1.0, 'mean_rows': 43.0}
- **H6_heldout_families** — SUPPORTED: {'F2_disamb': 1.0, 'F3_disamb': 0.9635416666666666, 'F3_joint32': 0.359375}
- **H7_both_salts** — SUPPORTED: {'salt1': 0.3020833333333333, 'salt2': 0.23958333333333334}

## Finding

The score was never the problem. The primitive is always *in* the exactly-consistent set;
the problem is that at 32 rows the set has ~3.8 members on F1 and ~4 at F3, so a
first-index tie-break is a guess. Adaptive disambiguation makes the set a singleton
and reaches the oracle on F1 (1.000) and 0.9635 on the unseen three-literal family,
using 43 rows on average — under half the cap.

**Limit:** constructed Boolean microcosm; the 16-literal + pair-XOR alphabet is
operator-declared; the exact-consistency test is exact for this disjunctive class, not
for arbitrary code; row reads are the stated budget, not wall-clock; no external reviewer.
