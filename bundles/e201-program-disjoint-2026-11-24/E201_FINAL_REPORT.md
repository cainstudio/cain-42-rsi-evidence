# E201 — Program-disjoint multi-family compounding

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: PARTIAL_TWO_STEPS.**

Promotion used **development only**; sealed tasks never entered promotion. 3 independent concept families, 16 development tasks and 48 program-disjoint sealed tasks per family, 5 examples and **200 unseen inputs** per sealed task; matched depth-4 control (24,000 candidates).

## Family A
- dev curve: [0.375, 0.625, 0.75, 0.75, 0.75]
- sealed curve: ['0.0625', '0.2917', '0.4167', '0.4167', '0.4167']
- steps: G1 vs G0 11/0 p=0.000488; G2 vs G1 6/0 p=0.0156; G3 vs G2 0/0 p=1; G4 vs G3 0/0 p=1
- library: 20; k counts: {2: 7, 3: 21, 4: 20}; final solved: 20/48

## Family B
- dev curve: [0.3125, 0.4375, 0.5, 0.5, 0.5]
- sealed curve: ['0.0000', '0.1250', '0.2083', '0.2083', '0.2083']
- steps: G1 vs G0 6/0 p=0.0156; G2 vs G1 4/0 p=0.0625; G3 vs G2 0/0 p=1; G4 vs G3 0/0 p=1
- library: 17; k counts: {2: 7, 3: 21, 4: 20}; final solved: 10/48

## Family C
- dev curve: [0.375, 0.6875, 0.8125, 0.875, 0.9375]
- sealed curve: ['0.0625', '0.2500', '0.5417', '0.6042', '0.7292']
- steps: G1 vs G0 9/0 p=0.00195; G2 vs G1 14/0 p=6.1e-05; G3 vs G2 3/0 p=0.125; G4 vs G3 6/0 p=0.0156
- library: 22; k counts: {2: 7, 3: 21, 4: 20}; final solved: 35/48

## Pooled
| step | child-only | parent-only | p |
|---|---|---|---|
| G1 vs G0 | 26 | 0 | 1.49e-08 |
| G2 vs G1 | 24 | 0 | 5.96e-08 |
| G3 vs G2 | 3 | 0 | 0.125 |
| G4 vs G3 | 6 | 0 | 0.01562 |

## Controls
| contrast | final-only | control-only | p |
|---|---|---|---|
| final_vs_depth4 | 14 | 24 | 0.9635 |
| final_vs_random | 57 | 0 | 6.939e-18 |
| final_vs_frozen | 59 | 0 | 1.735e-18 |
| final_vs_twox | 59 | 0 | 1.735e-18 |

## Verdicts
- H1: **SUPPORTED**
- H2: **SUPPORTED**
- H3: **NOT_SUPPORTED**
- H4: **SUPPORTED**
- H5: **SUPPORTED**
- H6: **SUPPORTED**

## Limits
- constructed string domain
- 3 designed concept families
- same team wrote engine/tasks/verifier
- no external reviewer
- no model calls
- one host
- the depth-4 control enumerates primitives only; it is matched on candidate count, not on library learning

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
