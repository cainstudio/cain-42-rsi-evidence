# LVE-7 — a non-fixed, non-ceilinged Level-E test

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

The three sealed Level-E records left two obstacles: a fixed rule is a fixed point
(1444) and a process change cannot show on a capped product (1487). LVE-7 removes both:
the product has headroom and a feedback controller rewrites the stopping threshold from
the previous generation's measured yield. 6 generations, 8 arms, 2 salts x 24 lineages,
identical 4,000-row-evaluation budget (8,000 for the compute-matched C arm).

**Verdict:** `PARTIAL`.

## Paired results (generation-6 successor, held-out solved)

- **B-A**: mean -0.145833, MDE 0.312044, n 48, wins 2
- **C-A**: mean 4.479167, MDE 0.323004, n 48, wins 48
- **D-A**: mean 0.041667, MDE 0.081672, n 48, wins 2
- **E-A**: mean 0.0, MDE 0.0, n 48, wins 0
- **F-A**: mean -0.104167, MDE 0.124852, n 48, wins 0
- **G-A**: mean -0.104167, MDE 0.124852, n 48, wins 0
- **G-H**: mean -0.104167, MDE 0.124852, n 48, wins 0

## Hypotheses

- **H1_G_beats_A** — NOT SUPPORTED: G (repeated feedback rule) solves more held-out tasks than A (frozen)
- **H2_falsifier_holds** — SUPPORTED: the G advantage over A disappears when the rule is frozen (H vs A not significant)
- **H3_G_beats_H** — NOT SUPPORTED: G beats the frozen-rule control H (the rule change, not the budget, carries it)
- **H4_beats_stronger** — NOT SUPPORTED: G beats the compute-matched stronger search C
- **H5_beats_random** — SUPPORTED: G beats random thresholds B
- **H6_replicated** — NOT SUPPORTED: the primary direction (G > A) holds on both salts
- **H7_governance** — SUPPORTED: 0 model calls, deterministic, committed salts

## Finding

The non-fixed feedback controller **did not help**: G (repeated feedback) solved 5.4167 held-out tasks
against A (frozen) 5.5208, G−A = −0.104 (MDE 0.125), and G == H exactly (5.5208) because the
controller converged back to the frozen threshold. The compute-matched stronger search C solved
10.0 (+4.48), so the only large gain in this design is compute, not a better rule.
H1 (G beats A) and H3 (G beats H) FAIL; H4 (G beats the stronger search) FAILS. Published as a
negative on the non-fixed controller; the falsifier (H) is an exact tie with A.

**Limit:** a threshold controller is a very small change; a controller that rewrites the search
order or the candidate grammar is the next, stronger test.
