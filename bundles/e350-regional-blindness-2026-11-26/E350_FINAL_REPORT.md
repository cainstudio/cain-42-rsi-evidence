# E350 — Final report: Regional Blindness of the Minimum Class Certificate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E348 priced independent per-row noise and named correlated
failure as its open limit. E350 tests the correlated case directly: a broken feature channel flips
every row in one of the 16 feature-value regions. A wrong rule is *hidden* by a region when every
certificate row on which it differs lies inside that region. A rule whose entire difference set
already lies inside one region is hidden for **every** certificate: the structural floor.

| quantity | result |
|---|---|
| instances (2 salts x 6 worlds x 2 conditions) | **24** |
| declared class K=2 / K=3 | **6,232** / **219,144** rules |
| minimum certificate rows (mean) | **6.58** |
| wrong rules hidden by some single-region fault: mean / min / max | **64,311.9** / **3,110** / **219,143** |
| instances with a **global** blind region (one fault blinds the whole certificate) | **8/24** |
| structural floor: mean / min / max | **199.7** / **54** / **977** |
| row-margin AUG4: mean rows / mean hidden | **24.92** / **763.5** |
| AUG4 still above the floor | **24/24** |
| diversity repair DIV: mean extra rows / mean hidden | **25.00** / **5,609.2** |
| DIV strictly improves on MIN | **24/24** |
| DIV within 4x of the floor / reaches the floor | **4/24** / **0/24** |
| random rows of the same count: mean hidden | **1,596.5** |
| instances where random beats DIV | **20/24** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_minimum_is_regionally_exposed | **SUPPORTED** | the minimum certificate is hidden by some single-region fault for >=50 wrong rules in every instance |
| H2_global_blind_regions_exist | **SUPPORTED** | in >=8/24 instances some region contains the whole certificate, so one feature fault blinds the entire audit |
| H3_structural_floor | **SUPPORTED** | every instance has at least one wrong rule whose entire difference lies inside one region (hidden for every certificate) |
| H4_diversity_repair | **NOT_SUPPORTED** | >=22/24 instances strictly reduce exposure and >=20/24 land within 4x of the structural floor |
| H5_row_margin_is_not_diversity | **SUPPORTED** | row-margin augmentation to 4 still leaves more hidden rules than the structural floor in >=20/24 |
| H6_replication | **NOT_SUPPORTED** | H1-H5 hold on the replication salt |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The minimum certificate is massively regionally exposed.** Some single-region fault hides a mean
   of **64,312** wrong rules (range 3,110–219,143).
   In **8/24** instances some region contains the *whole*
   certificate, so one broken feature channel blinds the entire audit.
2. **Part of the exposure is structural.** Mean floor **200** rules (range
   54–977) have their entire difference inside one region; no certificate can
   separate them under that fault.
3. **Row-margin is not regional diversity.** AUG4 raises the smallest per-row margin to 4 and cuts the
   exposure to a mean of **764** (rows 24.9), yet it stays
   above the floor in **24/24** instances.
4. **The greedy diversity repair helps but does not close the gap — and random rows beat it.** DIV cuts
   exposure in **24/24** instances, but lands within 4x of the floor in
   only **4/24** and never reaches it; random rows of the same
   count do better in **20/24** instances (mean
   1,597 vs 5,609).
5. **The preregistered repair claim failed.** H4 required within-4x-floor in >=20/24; measured
   4/24. H6 carried the same clause. The verdict is **NOT_SUPPORTED** and is
   published as such. H1, H2, H3 and H5 hold.

## Exploratory reading (not gated)

Regional exposure is a **different objective** from row count: a 25-row diversity heuristic leaves a
mean of **5,609** rules exposed, while random rows of the same count leave
**1,597**. The heuristic picks rows outside the currently worst region, which
concentrates on one region at a time; random rows break many region-specific blind sets at once. The
next mechanism should optimize regional coverage globally (a hitting set over region-specific blind
sets), not greedily. The structural floor remains regardless: rules whose whole difference is inside
one region are indistinguishable under that fault.

## What this does not show

Constructed exact-length DNF worlds; two exhaustive classes; regions are the 16 feature-value
half-spaces; a fault flips every row in one region; exposure counts *rules*, not a measured auditor
acceptance rate; the minimum certificate is the best-of-5 greedy hitting set; DIV is greedy and not
claimed minimum-cost. Rows are a design cost, not money or latency. One host, 0 model calls, engine
source withheld, external reviewer **NOT OBTAINED**; the standalone verifier recomputes every summary
and the verdict from the raw rows (record-level).

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 instances
with per-region exposure vectors, the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
