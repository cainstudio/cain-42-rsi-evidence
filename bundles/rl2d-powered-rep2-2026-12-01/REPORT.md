# RL-2D-REP — a powered, fresh-salt, held-out-family replication of RL-2D primitive scoring

**Verdict: `RL2D_REPLICATED_POWERED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

External review: **NOT_OBTAINED**. Independent reproductions: **0**. Model calls: **0** (no API spend).

## Why this record exists

RL-2D's authoritative record was **UNDERPOWERED** (n=96, MDE 0.2019 > SESOI 0.15, required n 174).
The only 'CONFIRMED' entry in `RL2D_V2_REPORT.json` is explicitly marked superseded: it is a
declared-class estimator that changes the no-XOR baseline — a different estimator, not a result.
This study settles the question at power, on fresh salts, with held-out families, and reports the
scope in which the advantage does and does not hold.

## Design

A world is a Boolean function over 8 features; the declared class is an OR of literals and one
pair-XOR. 96 worlds per family per salt, two fresh salts (n=192 per family).

| family | definition | role |
|---|---|---|
| F1 | XOR(a,b) OR c OR d | the original RL-2D world |
| F2 | XOR(a,b) | held out: the XOR alone (baseline is already exact) |
| F3 | XOR(a,b) OR c OR d OR e | held out: three literals instead of two |

Arms evaluate the same 28 pair-XOR candidates on the same 32 sampled rows. `OLD` picks by overlap
with the sample positives and then checks; `JOINT` fits every pruned candidate on the sample and
picks the best; `OLD_WIDE` gives the overlap rule 4× the sample rows (a sample-budget control).

## Result (solved rate on all 256 rows)

| family | NONE | OLD | OLD_WIDE | JOINT | RANDOM | ORACLE |
|---|---|---|---|---|---|---|
| F1 | 0.0000 | 0.1302 | 0.4062 | **0.7917** | 0.0469 | 1.0000 |
| F2 | 0.0000 | 1.0000 | 1.0000 | **1.0000** | 0.0469 | 1.0000 |
| F3 | 0.0000 | 0.0677 | 0.1094 | **0.4479** | 0.0365 | 1.0000 |

## Paired effect (JOINT − OLD)

| family | mean | 95% CI | MDE80 | McNemar p | outcome |
|---|---|---|---|---|---|
| F1 | +0.6615 | [+0.5884, +0.7345] | 0.1045 | 6.26e-34 | `CONFIRMED` |
| F2 | +0.0000 | [+0.0000, +0.0000] | 0.0000 | 1.00e+00 | `INFORMATIVE_NULL` |
| F3 | +0.3802 | [+0.3014, +0.4590] | 0.1126 | 8.26e-17 | `CONFIRMED` |

## The finding

- **F1, the original world:** the advantage replicates at power — **0.7917 vs 0.1302**, +0.6615
  [0.5884, 0.7345], n=192, McNemar p≈6e-34. The 4×-wider overlap control reaches only 0.4062, so
  the gain is not a sample-budget artifact.
- **F3, a held-out structure:** the advantage holds — **0.4479 vs 0.0677**, +0.3802.
- **F2, where the baseline is already exact:** both solve 1.0000 — no harm, and no gain to claim.
- **The scope:** fitting the candidate on the sample beats ranking by overlap **when the target
  needs literals to be disambiguated from the XOR**. When the target is the XOR alone, the
  overlap ranking is already optimal. The method is a fix for a specific selection weakness,
  not a universal scorer.

## Hypotheses, exactly as frozen

| # | claim | result |
|---|---|---|
| H1_F1_powered_confirmed | F1: joint - old >= 0.15 on fresh salts, n >= 174 per family, CI excludes 0 | **PASS** |
| H2_F1_beats_random | F1: joint - random >= 0.30 | **PASS** |
| H3_heldout_F3 | held-out F3 (three literals): joint - old >= 0.15 and CONFIRMED | **PASS** |
| H4_heldout_F2_no_harm | held-out F2 (the XOR alone, where the baseline is already exact): joint is not worse than old by more than 0.05 and both solve >= 0.95 | **PASS** |
| H5_not_a_sample_budget_artifact | the 4x-wider overlap control does not match joint on F1 (joint - old_wide >= 0.10) | **PASS** |
| H6_replication | F1 joint - old is CONFIRMED on both fresh salts | **PASS** |

## Reproduce

```
python3 verify_rl2rep_offline.py .
```

The verifier imports only the standard library and `cryptography`. It recomputes every family
aggregate, every paired statistic, every hypothesis and the verdict from `RL2D_REP_ROWS.json`,
then verifies the signed manifest and the Merkle root.
