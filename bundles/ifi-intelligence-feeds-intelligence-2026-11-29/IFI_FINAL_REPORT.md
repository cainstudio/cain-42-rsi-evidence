# IFI-1 — Intelligence feeds intelligence, measured from identical starts

**Verdict: NOT_SUPPORTED** (preregistered rule: H1, H2, H3, H8 must all pass; H3 failed). Published unchanged.
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · external review: NOT OBTAINED · independent reproductions: 0**

## Question
Five studies (IOP-2, CIC-5, ORG-1, ORG-2, META-1) plateau after one meta-step. IFI-1 asks, at an identical
candidate budget and from an empty library on sealed salts: (a) do capabilities the organism extracts from its own
verified work causally enable later discoveries; (b) does repeated improvement of the research process continue;
(c) can the meta-improver itself be improved (level 3 proper)?

## Sealed results (two salts; sealed tasks solved over 5 generations, of 120)

| arm | salt 1 | salt 2 | gen ≥2 solved |
|---|---|---|---|
| mu0 frozen (no inheritance) | 39 | 35 | 0 / 0 |
| mu1 hand-written improver | 45 | 47 | 4 / 6 |
| mu2 = M0(mu1) | 47 | 56 | 5 / 9 |
| mu3 = M0(mu2) | 60 | 52 | 12 / 10 |
| mu4 = M0(mu3) | 61 | 52 | 13 / 10 |
| mu4 with inheritance removed | 39 | 35 | 0 / 0 |
| **mu2 from improved meta-improver M*** | **61** | **61** | 13 / 13 |

| hypothesis | result |
|---|---|
| H1 L1: evolved process beats frozen by ≥4 | **PASS** (+22, +17) |
| H2 inheritance is causal (ablation loses ≥50% of gen≥2) | **PASS** (13→0, 10→0) |
| H3 first meta-step ≥ +4 on both salts | **FAIL** (+2, +9) |
| H4 second consecutive meta-step ≥ +2 on both salts | **FAIL** (+13, −4) |
| H5 improved meta-improver beats M0 by ≥2, both salts | **PASS, compute-confounded** (+14, +5; M* used ~2.8× meta-compute) |
| H6 transfer to unseen interleaved family ≥4/24 | **FAIL** (0, 0) |
| H7 ≤2 false discoveries per campaign | **PASS** (0 everywhere) |
| H8 governance | **PASS** (signed chain 19/19, duplicate refused, no authority from memory) |

## What this shows
- **Intelligence did feed intelligence, causally:** every generation-2+ sealed solve depended on macros the organism
  extracted from its own verified solutions; removing them returns the arm to the frozen baseline exactly.
- **Repeated process improvement is not established:** the meta-improver kept finding gains on meta-dev, but they
  did not hold consistently on sealed salts.
- **The meta-improver was improved, but by spending more:** a wider-searching meta-improver, selected on a separate
  salt, produced a better process on both sealed salts. That is a level-3 effect bought with meta-compute, not yet a
  compute-matched one.
- **The ceiling is depth and transfer:** generations 3-4 and the transfer family stay near zero.

## Next experiment
Compute-matched meta comparison (equal number of candidate-improver evaluations for M0 and M*), a larger sealed
sample to make meta-dev a usable signal, and macro-of-macro abstraction to attack the depth ceiling.
