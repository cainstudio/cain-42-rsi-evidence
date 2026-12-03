# E202 — Equal-search library vs depth-4

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: EQUAL_SEARCH_LIBRARY_SUPPORTED.**

The learned library gets **24,000 candidates and up to 4 entries**, matched to the depth-4 primitive search that beat it in E201; fresh program-disjoint salts; 3 families; 48 sealed tasks each; 200 unseen inputs; development-only promotion.

## Family A
- l4 curve: ['0.4792', '0.7292', '0.7917', '0.7917', '0.7917']
- l2 curve: ['0.0833', '0.2292', '0.4583', '0.4583', '0.4583']
- library 20; l4 final 38/48; l2 final 22/48; depth4 23

## Family B
- l4 curve: ['0.3125', '0.6042', '0.6250', '0.6250', '0.6250']
- l2 curve: ['0.0000', '0.1042', '0.1667', '0.1667', '0.1667']
- library 17; l4 final 30/48; l2 final 8/48; depth4 15

## Family C
- l4 curve: ['0.4792', '0.6875', '0.8125', '0.8125', '0.7708']
- l2 curve: ['0.0833', '0.2500', '0.3958', '0.4167', '0.6042']
- library 22; l4 final 37/48; l2 final 29/48; depth4 23

## Pooled l4
| step | child-only | parent-only | p |
|---|---|---|---|
| G1 vs G0 | 36 | 0 | 1.455e-11 |
| G2 vs G1 | 11 | 1 | 0.003174 |
| G3 vs G2 | 0 | 0 | 1 |
| G4 vs G3 | 1 | 3 | 0.9375 |

## Controls
| contrast | final-only | control-only | p |
|---|---|---|---|
| final_l4_vs_depth4 | 44 | 0 | 5.684e-14 |
| final_l4_vs_random | 91 | 0 | 4.039e-28 |
| final_l4_vs_frozen | 97 | 0 | 6.311e-30 |
| final_l4_vs_twox | 97 | 0 | 6.311e-30 |
| final_l2_vs_depth4 | 16 | 18 | 0.6962 |

## Verdicts
- H1: **SUPPORTED**
- H2: **SUPPORTED**
- H3: **SUPPORTED**
- H4: **SUPPORTED**
- H5: **SUPPORTED**
- H6: **SUPPORTED**
- H7: **NOT_SUPPORTED**

## Limits
- constructed string domain
- 3 designed families
- same team
- no external reviewer
- no model calls
- one host
- equal candidate budget is not equal wall-clock or energy

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
