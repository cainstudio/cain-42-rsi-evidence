# LEVEL-E4 — a heterogeneous product space (conditional policy vs single operator)

**Verdict: `LEVEL_E_NOT_SUPPORTED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

External review: **NOT_OBTAINED**. Model calls: **0** ($0).

## Design

Mixture of X = `XOR(a,b) OR c OR d` and Z = `c OR d OR e`. `joint` and `overlap` are **forced** to use
an XOR atom; `litmax` may not. A single operator cannot serve both structures; a conditional policy can.

| salt | FROZEN | RANDOM policy | POLICY (gated) | ORACLE |
|---|---|---|---|---|
| leve4-alpha H1 | 0.275 | 0.375 | 0.150 | 0.375 |
| leve4-alpha H2 | 0.025 | 0.325 | 0.250 | 0.325 |
| leve4-beta H1 | 0.150 | 0.300 | 0.300 | 0.300 |
| leve4-beta H2 | 0.000 | 0.250 | 0.250 | 0.250 |

## The finding

**Level E is not established.** The conditional product class *is* worth a large improvement on the shifted
held-out mixture (H2 passes on both salts), but the gated process **failed to beat a matched random search of
the same class** (H3 fails) and lost on salt 1 because a 5-world screen eliminated the correct threshold.

The bottleneck has moved: from *product space* (LEVEL-E3) to **selection reliability under a 60-evaluation
meta-budget**. A policy search that selects on 5 worlds is a coin flip; the next design must buy more
selection evidence (or use a paired/sequential selection) rather than add more mechanisms.

## Hypotheses, exactly as frozen

| # | claim | result |
|---|---|---|
| H1_policy_beats_frozen_H1 | POLICY improvement - FROZEN improvement >= 0.10 on H1 (50/50), both salts | **FAIL** |
| H2_policy_beats_frozen_shifted | the same on H2 (30/70 shifted mixture), both salts | **PASS** |
| H3_beats_random_policy | POLICY > RANDOM by >= 0.05 on both families, both salts | **FAIL** |
| H4_budget_matched | FROZEN, RANDOM and POLICY each spend exactly 60 evaluations | **PASS** |
| H5_product_differs | POLICY returns a different product from FROZEN on both salts | **PASS** |
| H6_replicated | H1 and H2 hold on both fresh salts | **FAIL** |

## Reproduce

```
python3 verify_leve4_offline.py .
```
