# E205 — New-family replication of the equal-search library

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: NOT_SUPPORTED.**

Three fresh concept families (D/E/F), fresh salts, the E202 equal-search design: the library gets 24,000 candidates/4 entries vs depth-4 primitive 24,000; 48 sealed tasks per family; 200 unseen inputs; development-only promotion.

## Family G
- l4 curve: ['0.6042', '0.8958', '0.9167', '0.9167', '0.9167']
- l2 curve: ['0.0625', '0.2500', '0.7500', '0.7500', '0.7500']
- library 23; l4 final 44/48; l2 final 36/48; depth4 29

## Family H
- l4 curve: ['0.5833', '0.7708', '0.7708', '0.7708', '0.7708']
- l2 curve: ['0.1250', '0.2292', '0.2292', '0.2292', '0.2292']
- library 15; l4 final 37/48; l2 final 11/48; depth4 28

## Family I
- l4 curve: ['0.3333', '0.3333', '0.3333', '0.3333', '0.3333']
- l2 curve: ['0.0208', '0.0208', '0.0208', '0.0208', '0.0208']
- library 12; l4 final 16/48; l2 final 1/48; depth4 16

## Pooled l4
| step | child-only | parent-only | p |
|---|---|---|---|
| G1 vs G0 | 23 | 0 | 1.192e-07 |
| G2 vs G1 | 1 | 0 | 0.5 |
| G3 vs G2 | 0 | 0 | 1 |
| G4 vs G3 | 0 | 0 | 1 |

## Controls
| contrast | final-only | control-only | p |
|---|---|---|---|
| final_l4_vs_depth4 | 24 | 0 | 5.96e-08 |
| final_l4_vs_random | 85 | 0 | 2.585e-26 |
| final_l4_vs_frozen | 87 | 0 | 6.462e-27 |
| final_l4_vs_twox | 87 | 0 | 6.462e-27 |
| final_l2_vs_depth4 | 13 | 38 | 0.9999 |

## Verdicts
- H1: **SUPPORTED**
- H2: **NOT_SUPPORTED**
- H3: **SUPPORTED**
- H4: **SUPPORTED**
- H5: **SUPPORTED**
- H6: **SUPPORTED**
- H7: **NOT_SUPPORTED**

## Limits
- 3 fresh constructed families
- same team
- no external reviewer
- no model calls
- equal candidate budget, not wall-clock/energy
- E201 l2 under-budget

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
