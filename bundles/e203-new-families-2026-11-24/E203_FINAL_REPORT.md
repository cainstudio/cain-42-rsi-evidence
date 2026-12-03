# E203 — New-family replication of the equal-search library

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: NOT_SUPPORTED.**

Three fresh concept families (D/E/F), fresh salts, the E202 equal-search design: the library gets 24,000 candidates/4 entries vs depth-4 primitive 24,000; 48 sealed tasks per family; 200 unseen inputs; development-only promotion.

## Family D
- l4 curve: ['0.2292', '0.2917', '0.2917', '0.2917', '0.2917']
- l2 curve: ['0.0208', '0.0625', '0.0625', '0.0625', '0.0625']
- library 15; l4 final 14/48; l2 final 3/48; depth4 11

## Family E
- l4 curve: ['0.5625', '0.8125', '0.8125', '0.8125', '0.8125']
- l2 curve: ['0.0208', '0.1042', '0.1042', '0.1042', '0.1042']
- library 14; l4 final 39/48; l2 final 5/48; depth4 27

## Family F
- l4 curve: ['0.2917', '0.4583', '0.4583', '0.4583', '0.4583']
- l2 curve: ['0.0208', '0.1458', '0.1458', '0.1458', '0.1458']
- library 16; l4 final 22/48; l2 final 7/48; depth4 14

## Pooled l4
| step | child-only | parent-only | p |
|---|---|---|---|
| G1 vs G0 | 26 | 3 | 7.618e-06 |
| G2 vs G1 | 0 | 0 | 1 |
| G3 vs G2 | 0 | 0 | 1 |
| G4 vs G3 | 0 | 0 | 1 |

## Controls
| contrast | final-only | control-only | p |
|---|---|---|---|
| final_l4_vs_depth4 | 26 | 3 | 7.618e-06 |
| final_l4_vs_random | 72 | 0 | 2.118e-22 |
| final_l4_vs_frozen | 72 | 0 | 2.118e-22 |
| final_l4_vs_twox | 72 | 0 | 2.118e-22 |
| final_l2_vs_depth4 | 0 | 37 | 1 |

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
- the E201 l2 is under-budget

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
