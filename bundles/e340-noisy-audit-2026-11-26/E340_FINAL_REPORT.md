# E340 — Pooled certificate audits under a noisy label oracle

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Every audit in this line assumed exact labels. A real verifier may read a wrong label with
probability `eps`. Does count-only auditing survive label noise, how does pooling change the
false-refusal rate, and what does a count tolerance buy and cost?

## Design (frozen before any sealed world)

- E306 exact-length DNF worlds (A 8/3/3, B 9/4/3), panels `honest3` and `two_decoy3`, fresh
  committed salts.
- 2 salts × 2 grammars × 6 worlds × 2 panels = **48 identifications**; each accepted claim is
  reduced to the E306 greedy-minimal certificate.
- Label noise: each queried label is flipped independently with probability `eps`. A group
  passes when |claimed count − observed count| ≤ t; the audit rejects on the first group
  beyond t.
- Arms: exact row and group-8; 1% noise (row, group 8); 5% noise (row, group 8, group 8 with
  tolerance 1 and 2, group 2, group 16, group 8 × 6); 10% noise at group 8.
- **100 Monte Carlo draws** per certificate and arm. 0 model calls, $0 API.
- Thresholds were calibrated on the published E338 rows (disclosed in the preregistration);
  E340 uses fresh salts and fresh worlds.

## Measured (48 runs; mean certificate 17.44 rows)

| arm | detection of captured | false refusal of honest | count queries | cost vs ROW |
|---|---|---|---|---|
| `ROW_EXACT` | 100.0% | 0.0% | 17.38 | 1.000× |
| `G8_3_EXACT` | 99.5% | 0.0% | 7.62 | 0.439× |
| `ROW_E01` | 100.0% | 16.3% | 17.38 | 1.000× |
| `G8_3_E01` | 99.7% | 39.0% | 7.62 | 0.439× |
| `ROW_E05` | 100.0% | 58.2% | 17.38 | 1.000× |
| `G8_3_E05` | 99.8% | 92.4% | 7.62 | 0.439× |
| `G8_3_E10` | 100.0% | 98.7% | 7.62 | 0.439× |
| `G8_3_E05_T1` | 83.5% | 15.5% | 7.62 | 0.439× |
| `G8_6_E05_T1` | 95.8% | 29.9% | 15.25 | 0.878× |
| `G8_3_E05_T2` | 29.7% | 0.6% | 7.62 | 0.439× |
| `G2_3_E05_T1` | 54.0% | 3.1% | 26.75 | 1.540× |
| `G16_3_E05_T1` | 70.5% | 23.7% | 4.50 | 0.259× |

| hypothesis | verdict |
|---|---|
| `H1_exact_arms_replicate` | **NOT_SUPPORTED** |
| `H2_one_percent_manageable` | **NOT_SUPPORTED** |
| `H3_five_percent_breaks_specificity` | **SUPPORTED** |
| `H4_pooling_amplifies_noise` | **SUPPORTED** |
| `H5_tolerance_recovers_liveness` | **SUPPORTED** |
| `H6_tolerance_two_trades_more` | **SUPPORTED** |
| `H7_repetition_under_noise` | **SUPPORTED** |
| `H8_replication` | **NOT_SUPPORTED** |
| `H9_external_review` | **BLOCKED** |

**Verdict: NOT_SUPPORTED** (5 SUPPORTED of the gated hypotheses).
Failed: `H1_exact_arms_replicate`, `H2_one_percent_manageable`, `H8_replication`.

## What the result means

- **Label noise, not aliasing, is the dominant cost of pooled auditing.** At 1% label noise a
  row audit refused 16.3% of true claims; three group-8
  partitions refused **39.0%** — because the pooled audit
  reads every certificate label three times. At 5% the row audit refused
  58.2% and the pooled audit **92.4%**
  (H3 and H4 SUPPORTED).
- **A count tolerance buys liveness at a steep detection price.** Tolerance 1 dropped false
  refusals to 15.5% while detection fell to
  83.5%; tolerance 2 dropped refusals to
  0.6% and detection to
  29.7% (H5, H6 SUPPORTED). A ±1 tolerance hides exactly the
  near-miss rules the audit exists to catch.
- **More repetition is more noise exposure.** Group 8 × 6 under 5% noise and tolerance 1
  detected 95.8% (better than × 3's
  83.5%) and refused 29.9%
  of true claims (worse than × 3's 15.5%) (H7 SUPPORTED).
- **The preregistered exactness gate missed.** Group-8 × 3 on fresh salts detected
  99.5%, not ≥99.9%: a few captured certificates alias with
  probability 1–4% under a new salt, so the E338 100% figure is salt-dependent. H1 is
  NOT_SUPPORTED exactly as written.
- **1% noise is not "manageable" at 3 passes.** H2 required ≤15% false refusals at 1% noise;
  measured 39.0%. The gap is mechanical: a 3-pass pooled audit
  reads about 3× the labels, and each read can be wrong.
- **Exploratory model (not preregistered):** the false-refusal rate tracks
  `1 − (1 − eps)^(k·|X|)` — one minus the chance every label read is clean. Observed vs model:

| arm | model | observed | gap (points) |
|---|---|---|---|
| `ROW_E01` | 16.1% | 16.3% | 0.3 |
| `G8_3_E01` | 40.9% | 39.0% | 1.9 |
| `ROW_E05` | 59.1% | 58.2% | 0.9 |
| `G8_3_E05` | 93.2% | 92.4% | 0.8 |
| `G8_3_E10` | 99.6% | 98.7% | 0.9 |

  The fit is within about 1 point. The operational consequence is direct: a pooled audit's
  noise cost is set by **label reads**, not by count queries.

## Disclosures

- **D1:** the first launch crashed while building the label dictionary for the first cell (a
  typo in a comprehension). No identification completed and no row was retained; the mapping
  was corrected and no world, panel, certificate, arm, noise rate, tolerance, draw count or
  threshold changed.
- **H1, H2 and H8 failed as written** and are published as failures. H8 failed because it
  carried the H2 clause.

## Limits

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- label noise is independent per queried label at a fixed rate; a correlated, adversarial or biased counter is out of scope
- the counter is otherwise exact; money, latency and privacy budget per query are not priced
- tolerance t accepts any group whose count differs by at most t; the audit rejects on the first group beyond tolerance
- 100 Monte Carlo draws per certificate and arm; rates are estimates with sampling error of order 1-3 points
- certificates are greedy-minimal; group sizes and repetition counts are fixed in advance
- one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; same team wrote worlds, learner, noise model and verifier
- no third-party audit; not general intelligence; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## Evidence

- Bundle: `artifacts/e340/bundle/`; public `https://clawx.click/evidence/e340-noisy-audit-2026-11-26/`
- Standalone verifier `verify_e340_offline.py` (stdlib + `cryptography`, imports no CAIN code)
- Raw rows, per-arm accept rates, chain, manifest signature, Merkle root and salt reveal.
