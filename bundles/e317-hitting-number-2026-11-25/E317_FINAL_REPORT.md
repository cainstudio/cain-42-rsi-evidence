# E317 — Final report: the certificate family's hitting number

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: OVERLAP_GOVERNED_DENIAL_SUPPORTED.** E316 reported one-lie denial = 1/k for k
certificates. That is a **best case**: it assumes a lie can hit at most one certificate.
E317 measures the certificate row sets and finds they overlap just enough to matter.

| k | mean Jaccard overlap | mean max one-row coverage | one-lie denial | mean hitting number τ | forgery at cheapest m |
|---|---|---|---|---|---|
| 2 | 3.93% | **1.75** | **87.5%** | **1.25** | 50.0% |
| 4 | 3.35% | **2.13** | **53.3%** | **2.26** | 25.0% |

E316's law would give 50% and 25%. The measured one-lie denial is
**87.5%** and **53.3%**; guaranteed denial costs **1.25** and **2.26** lies,
not k. The overlap is tiny — about **3.3%** Jaccard at k=4 — but denial needs only one
shared row, so a small overlap has a large effect.

## The law

A lie at row r denies every certificate whose row set contains r. Define
`cover(r) = {i : r ∈ X_i}`. Then:

- one-lie denial = `max_r |cover(r)| / k`, not `1/k`;
- the guaranteed-denial cost is the family's **hitting number** τ, not k;
- τ ≤ k, and τ < k whenever the certificates share a row with a small hitting set.

The measured law held in **47/47** families (H4).

## Headline numbers

| quantity | value |
|---|---|
| runs | 48 |
| captured families (k=2 / k=4) | 24 / 23 |
| overlap present (max_cover ≥ 2 at k=4) | 100% |
| mean one-lie denial at k=2 / k=4 | **87.5% / 53.3%** |
| mean hitting number at k=2 / k=4 | **1.25 / 2.26** |
| τ < k at k=4 | 100% |
| forgery at cheapest m (k=4) | 25.0% (unchanged) |
| model calls / API spend | 0 / $0 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_overlap_exists | **SUPPORTED** |
| H2_one_lie_beats_one_over_k | **SUPPORTED** |
| H3_hitting_number_below_k | **SUPPORTED** |
| H4_denial_equals_max_cover_over_k | **SUPPORTED** |
| H5_forgery_price_unchanged | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **E316's 1/k was a best case.** With k=4 the certificates share rows; one lie denies
   **53.3%** of the time, not 25%. With k=2 it denies **87.5%**, not 50%.
2. **Small overlap, large effect.** Mean Jaccard is only **3.3%**, but denial needs one
   shared row, so the max one-row coverage is **2.13** of 4.
3. **The true denial price is the hitting number.** τ is **2.26** at k=4 and **1.25**
   at k=2; τ < k in every k=4 family. Guaranteed denial is cheaper than E316's k.
4. **Forgery is unchanged.** At the cheapest contamination the attacker still needs to buy
   the selected certificate: **25.0%** at k=4, matching E316.
5. **Redundancy is not independence.** Issuing k certificates from the same learner buys less
   denial resistance than the label says unless the certificates are made row-disjoint or the
   verifier accounts for the actual family structure.

## Evidence

Signed bundle `e317-hitting-number-2026-11-25` · standalone verifier `verify_e317_offline.py` ·
tamper suite · SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
