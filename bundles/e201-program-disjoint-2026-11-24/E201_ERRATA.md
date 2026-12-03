# E201 errata — sealed per-step aggregation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

The first E201 run report (`E201_RUN_REPORT_ORIGINAL.json`, generated at the first run) computed the per-step
statistics from the **development** solved sets: G1 11/0, G2 5/0. That was an aggregation bug, caught before
publication by the standalone verifier.

The experiment's data are the **sealed** solved sets. The search, the accepted libraries, the sealed and control
solved sets and the verdict are unchanged. The corrected per-step statistics from the sealed rows are:

- Family A: G1 11/0, G2 6/0
- Family B: G1 6/0, G2 4/0
- Family C: G1 9/0, G2 14/0
- **Pooled: G1 26/0 (p ~1.5e-8), G2 24/0 (p ~6e-8)**

The **depth-4 control still dominates**: final 14 vs depth-4 24, p 0.9635. The corrected verdict remains
**PARTIAL_TWO_STEPS** (H1/H2 supported; H3 NOT_SUPPORTED; H4/H5 supported).

The original report is preserved as `E201_RUN_REPORT_ORIGINAL.json`; the corrected report is
`E201_RUN_REPORT.json`. The correction is recorded, not hidden; the preregistration and salts are unchanged.
