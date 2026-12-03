# LVE-8 — Level E with a grammar-rewriting improver

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

LVE-7 showed a scalar threshold is too weak and compute dominates. LVE-8 changes the
object of improvement: the process keeps a weight over the 8 input bits that orders
candidate bit-sets, and rewrites it from the winners of each generation. The hidden
target drifts at generation 4, so the grammar must learn and re-learn. 6 generations,
8 arms, 2 salts x 12 lineages, identical 4,000-row budget (8,000 for the C arm).

**Verdict:** `PARTIAL`.

## Paired results (generation-6 successor, held-out solved)

- **B-A**: mean -0.333333, MDE 2.855632, n 24, wins 4
- **C-A**: mean 2.333333, MDE 2.124499, n 24, wins 7
- **G-A**: mean -0.333333, MDE 3.158354, n 24, wins 5
- **G-H**: mean 0.333333, MDE 2.516756, n 24, wins 4

## Hypotheses

- **H1_G_beats_A** — NOT SUPPORTED: G (repeated grammar rewrite) beats A (frozen) at generation 6
- **H2_falsifier** — SUPPORTED: the gain vanishes when the grammar is frozen (H vs A not significant)
- **H3_G_beats_H** — NOT SUPPORTED: G beats the frozen-grammar control H
- **H4_beats_stronger** — NOT SUPPORTED: G beats the compute-matched stronger search C
- **H5_beats_random** — NOT SUPPORTED: G beats random grammars B
- **H6_replicated** — NOT SUPPORTED: G > A on both salts
- **H7_governance** — SUPPORTED: 0 model calls, deterministic, committed salts

## Finding

The grammar rewrite did **not** produce a significant gain. G (repeated rewrite with decay) solved
5.333 vs A 5.667 (G−A −0.333, MDE 3.158); the frozen-grammar control H solved 5.000. The pure
experience-weights arm E solved 7.667 (+2.0 over A), but the between-lineage variance is so large
that the design cannot decide it (MDE 3.16 of 8). The compute-matched stronger search C solved 8.0.
**The design is underpowered, not the hypothesis resolved.** The drift at generation 4 is the
likely variance source; a powered follow-up needs far more lineages or a stable-era design.

**Limits:** constructed microcosm; one weight-based grammar; the drift is designed; 0 model calls;
no external reviewer.
