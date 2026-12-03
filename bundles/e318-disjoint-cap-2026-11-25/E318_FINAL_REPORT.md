# E318 — Final report: disjointness is scarce

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: DISJOINT_CAP_SUPPORTED.** E317 showed that overlapping certificates let one
lie deny several, and that the true denial price is the family's hitting number. The obvious
defence is to make the certificates row-disjoint. E318 measures the supply.

| quantity | value |
|---|---|
| captured families | 24 |
| families with a row-disjoint pair | **91.7%** |
| families with a row-disjoint triple | 4.2% |
| families with four disjoint certificates | **0.0%** |
| mean largest disjoint sub-family | **1.96** (of 4) |
| full overlapping family, one-lie denial | 55.2% |
| largest disjoint family, one-lie denial | **53.5%** |

Disjoint sub-family size distribution:

| largest disjoint k | families |
|---|---|
| 1 | 2 |
| 2 | 21 |
| 3 | 1 |

The disjoint family is almost always **two** and never four. Two disjoint certificates deny
**50%** of the time and four overlapping certificates deny **55.2%** — the overlap buys
almost nothing over the disjoint pair it contains. Issuing more certificates from the same
learner cannot buy 4-fold disjoint protection.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_disjoint_pair_exists | **SUPPORTED** |
| H2_no_disjoint_quad | **SUPPORTED** |
| H3_disjoint_price_law | **SUPPORTED** |
| H4_disjoint_not_worse | **SUPPORTED** |
| H5_disjoint_family_is_small | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Disjointness is scarce.** A disjoint pair exists in **91.7%** of captured families;
   a disjoint triple in 4.2%; a disjoint quad in **0.0%**.
   The mean largest disjoint family is **1.96**.
2. **The disjoint price law holds.** Every disjoint family has max one-row coverage 1 and
   hitting number equal to its size, so one-lie denial is exactly 1/k (H3).
3. **Overlap buys little.** The full overlapping family denies **55.2%**; the largest
   disjoint family denies **53.5%**. In at least 80% of families the disjoint family is
   within 0.05 of the overlapping one (H4).
4. **The cap is row scarcity.** The learner spends most of the informative rows on the first
   certificate; later certificates reuse them. Disjoint redundancy would need a learner
   constrained to unused rows, at a label cost not measured here.
5. **Replication.** The replication salt repeats the pair fraction and the comparison.

## Evidence

Signed bundle `e318-disjoint-cap-2026-11-25` · standalone verifier `verify_e318_offline.py` ·
tamper suite · SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
