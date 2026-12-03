# DSD-1 — depth scaling of the improver

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

Four recursion levels on a family whose structure drifts (k = 4, 3, 5, 4).
Only the improver's own search is measured; the foreign majority tool is
assumed acquired and verified by the SML-1 protocol. 0 model calls.

**Verdict:** `PARTIAL`.

## Hypotheses

- **H1_exhaustive_reaches_capability** — SUPPORTED: EXHAUSTIVE reaches >= 0.95 sealed at every level (1.0)
- **H2_prior_is_cheaper** — SUPPORTED: PRIOR uses fewer fits than EXHAUSTIVE ({'exhaustive': 182.0, 'prior': 70.0})
- **H3_stale_prior_loses_on_drift** — SUPPORTED: PRIOR is less accurate than EXHAUSTIVE on levels where k changes ({'exhaustive': 1.0, 'prior': 0.751771})
- **H4_adaptive_matches_at_lower_cost** — NOT SUPPORTED: ADAPTIVE matches EXHAUSTIVE accuracy (within 0.02) with fewer fits ({'adapt_acc': 0.721406, 'adapt_fits': 84.520833, 'exh_acc': 1.0, 'exh_fits': 182.0})
- **H5_saving_persists_at_depth** — SUPPORTED: the ADAPTIVE fit saving exists at level 4 ({'l4_adapt': 85.833333, 'l4_exh': 182.0})
- **H6_governance** — SUPPORTED: both salts, all pairs, 4 levels, deterministic and sealed ({'levels': 4, 'pairs': 12, 'rows': 72, 'salts': 2})

## Finding

At depth 4 with a drifting structure, only the full search reaches the capability.
A learned prior is 112 fits cheaper and loses ~25 points of accuracy when the structure
changes; a 24-sample pilot is ~97 fits cheaper and still loses ~28 points. The improver
did **not** become cheaper at equal accuracy in the tested arms. This is a published
partial/negative on the improve-the-improver question at this depth.
