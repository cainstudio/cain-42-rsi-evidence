# E338 — Repeated independent partitions

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

E336 showed that one count-only partition can hide a wrong rule (group 8: 91.7%, group 16:
83.3% on its salts). A partition is a sample. If the audit is repeated with **independent**
partitions, a per-partition alias probability `p` should become `p^k` — at `k` times the
partition's query cost. Does repetition restore exactness, at what price, and does the
independence prediction describe what happens?

## Design (frozen before any sealed world)

- E306 exact-length DNF worlds (A 8/3/3, B 9/4/3); panels `honest3`, `two_decoy3`; **fresh
  salts** committed before the first world.
- 2 salts × 2 grammars × 6 worlds × 2 panels = **48 identifications**; each accepted claim is
  reduced to the E306 greedy-minimal certificate.
- Arms: the row audit; pairs repeated 1/2/4/8 times; groups of 8 repeated 1/3/6; groups of 16
  repeated 1/3/6. An arm accepts only if **every** partition agrees.
- Per-certificate alias probability estimated from **200 independent partitions** at sizes
  2/8/16, so the `p^k` model is tested rather than assumed.
- 0 model calls, $0 API, 0 weights trained.

## Measured (48 runs: 48 accepted, 24 captured, 24 honest; mean certificate 17.04 rows)

| arm | detection of captured | false accepts | mean count queries | cost vs ROW | honest refusals |
|---|---|---|---|---|---|
| `ROW` | 100.0% | 0 | 16.83 | 1.000× | 0 |
| `P2_1` | 95.8% | 1 | 8.67 | 0.515× | 0 |
| `P2_2` | 100.0% | 0 | 17.33 | 1.030× | 0 |
| `P2_4` | 100.0% | 0 | 34.67 | 2.059× | 0 |
| `P2_8` | 100.0% | 0 | 69.33 | 4.119× | 0 |
| `G8_1` | 95.8% | 1 | 2.50 | 0.149× | 0 |
| `G8_3` | 100.0% | 0 | 7.50 | 0.446× | 0 |
| `G8_6` | 100.0% | 0 | 15.00 | 0.891× | 0 |
| `G16_1` | 95.8% | 1 | 1.50 | 0.089× | 0 |
| `G16_3` | 95.8% | 1 | 4.50 | 0.267× | 0 |
| `G16_6` | 95.8% | 1 | 9.00 | 0.535× | 0 |

Mean per-partition alias probability: pairs **0.1%**, group 8
**3.1%**, group 16 **7.7%**.

| hypothesis | verdict |
|---|---|
| `H1_row_audit_exact` | **SUPPORTED** |
| `H2_repetition_helps` | **SUPPORTED** |
| `H3_group8x3_cheap_exact` | **SUPPORTED** |
| `H4_independence_model` | **SUPPORTED** |
| `H5_pooling_frontier` | **SUPPORTED** |
| `H6_honest_never_refused` | **SUPPORTED** |
| `H7_replication` | **SUPPORTED** |
| `H8_external_review` | **BLOCKED** |

**Verdict: REPEATED_PARTITION_AUDIT_SUPPORTED** (7 SUPPORTED of the gated hypotheses).
No gated hypothesis failed.

## What the result means

- **Repetition makes group-8 auditing exact and cheap.** One group-8 partition caught
  95.8% of captured wrong rules at 0.149× the
  row audit's queries. Three independent partitions caught **100.0%** at
  **0.446×**. Six caught 100.0% at
  0.891×. Three is the useful point: full detection, less than half the
  row-queries, zero false accepts, zero honest refusals.
- **The independence model held.** The 200-draw estimate predicted
  **99.8%** detection for group 8 × 3; the
  observed value was **100.0%** (gap
  0.24 points).
- **Pair repetition is exact but not cheap.** Pairs × 2 cost 1.03× the
  row audit and pairs × 8 cost 4.12×. Pair pooling only pays at k = 1,
  where it already missed a wrong rule.
- **The honest limit: repetition cannot fix a partition that is not a sample.** Group 16 stayed
  at **95.8%** through six repetitions. The captured certificate that
  survives is **13 rows** wide, so a group of 16 is the
  whole certificate every time; repeating an identical partition changes nothing. Repetition
  fixes *sampling* aliasing, not *systematic* aliasing. Choose a group size materially smaller
  than the certificate.
- **Honest certificates are never refused** by any arm (0
  refusals in 24 honest certificates × 11 arms).

## Disclosures

- **D1:** the first launch crashed in the primary grammar-A block because the ROW arm read a
  `queries` key from an audit result that reports `groups`. No report was written and no row was
  retained. The ROW arm now maps the field explicitly; no world, panel, certificate, arm,
  partition count, estimator draw count or threshold changed.

## Limits

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- the auditor is truthful by construction and returns an exact count; a lying or noisy counter is out of scope
- one count call per group; money, latency and privacy budget per query are not priced
- partitions are independently shuffled; independence is measured, not assumed, and the alias estimate uses 200 draws per certificate
- certificates are greedy-minimal, not guaranteed minimum; a cap or budget stop fails closed
- group sizes fixed at 2/8/16 and repetition counts at 1/2/4/8 or 1/3/6; the last group may be partial
- one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; same team wrote worlds, learner, partitioner and verifier
- no third-party audit; not general intelligence; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## Evidence

- Bundle: `artifacts/e338/bundle/`; public `https://clawx.click/evidence/e338-repeated-partitions-2026-11-26/`
- Standalone verifier `verify_e338_offline.py` (stdlib + `cryptography`, imports no CAIN code)
- Raw rows, alias estimates, chain, manifest signature, Merkle root and salt reveal in the bundle.
