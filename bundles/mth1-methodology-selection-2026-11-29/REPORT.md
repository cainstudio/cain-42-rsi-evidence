# MTH-1 — is the selection methodology an object of improvement?

**Verdict: `METHODOLOGY_IMPROVEMENT_BOUNDED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Two methods spend the same **700 evaluations** to choose one of seven operator sets for CLADDER
reading: UNIFORM (7×100 rows) and HALVING (7×20 → 3×80 → 2×160). Both are scored on a held-out
family they never select on, over 8 seeds × 2 salts.

## The finding: a method only matters where the choice is close

On the **dominant field** (all seven operator sets, where FULL wins by ~0.06) the methods agree
**100% / 100%** and the
held-out difference is exactly **0**: no methodology can help when one candidate dominates.

On the **close field** (the four near-tied sets) halving beats uniform by
**+0.0259 / +0.0113** held-out accuracy,
with **5 wins / 0 losses**
across 16 seed-runs (sign test p = 0.0625).

The choice was made on salt 1 and **transferred** to salt 2 (mean delta +0.0113).

| | alpha | beta |
|---|---|---|
| mean Δ held-out (halving − uniform) | +0.0259 | +0.0113 |
| wins / losses | 3 / 0 | 2 / 0 |
| estimate error uniform / halving | 0.036369 / 0.033104 | 0.057143 / 0.026597 |

The verdict is **BOUNDED**, not SUPPORTED: five discordant pairs and p = 0.0625 is directional
evidence, not proof. The scientific content is the **interaction**: methodology changes the
outcome only when candidates are close, and the same change is worthless on a dominant field.

Governance parity: 40/40 sampled
evaluations matched the offline reference through the production boundary.

## Limits

- one benchmark (CLADDER), one candidate family (7 operator sets), constructed families
- the science is computed directly; governance parity is verified on a 40-evaluation sample, not on all 24,640
- the selection objective (sample mean) is not cost-aware and ignores variance
- no external reviewer; single host

## Verify

    python3 verify_mth1_offline.py .
