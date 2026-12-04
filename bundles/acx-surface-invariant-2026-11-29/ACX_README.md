# ACX — verified surface-invariant causal reading

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict:** `SURFACE_INVARIANT_CAPABILITY_SUPPORTED`. The composite capability is **TRANSFER-TESTED** in the local registry.

## What changed
A fixed symbolic Pearl-3-rung solver (E161) loses **30.93 points** on CLADDER after meaning-preserving surface changes (shuffled facts, percent words, two synonym families). ACX adds and verifies a composable normalisation layer:
`synonym canonicalisation -> percent normalisation -> semantic fact reordering`.
The solver itself is unchanged.

## Confirmatory measurements
| family | BASE | FULL (primary) | FULL (replication) |
|---|---:|---:|---:|
| original | 0.8971 | 0.8971 | 0.8844 |
| combo_a | 0.5877 | 0.8735 | 0.8770 |
| unseen_b | 0.5794 | 0.8809 | 0.8706 |

H1–H7, H9 and H10 pass. The per-query-type meta-policy (H8) **fails**: it overfits the development query-type distribution and loses 5.2 points on the held-out family. That negative is preserved.

## Operational activation
`scripts/evolution_acx/activation_acx.py` replays 240 held-out `unseen_b` tasks through the registry and operational selector: **144/240** baseline vs **192/240** with the capability, and the capability is selected on **240/240** tasks.

## Boundaries
The capability normalises surface form; it does not improve causal reasoning. It is not a customer deployment, no external reviewer has signed it, and the two salts share one host and dataset family. See `ACX_LIMITATIONS.md`.

## Reproduce
```
python3 -m cain.acx.run
python3 scripts/evolution_acx/activation_acx.py
python3 -I verify_acx_offline.py .
```
