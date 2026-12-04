# E342 — An adaptive two-level audit under a noisy label oracle

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

E341 compared fixed policies: a ±1 tolerance (cheap but blind), a three-read median (exact but
costly in liveness), and split-on-mismatch (better at high noise). Can a **two-level cascade** —
read once, re-read only on disagreement, split only if the re-read still disagrees — dominate
all of them across noise rates?

## Design (frozen before any sealed world)

- E306 exact-length DNF worlds (A 8/3/3, B 9/4/3), panels `honest3`/`two_decoy3`, fresh salts.
- 48 identifications; 1/3/5/10% independent per-read label noise at group 8.
- Policies: T1, R3, SPLIT, TWO at each rate; exact row audit (ROW_EXACT) and three-pass row
  audit (ROW3_E00) as controls. **100 Monte Carlo draws** per certificate and arm.
- 0 model calls, $0 API. Thresholds calibrated on published E338 rows (disclosed).

## Measured (48 runs; mean certificate 17.75 rows)

| arm | detection | false refusal | mean label reads |
|---|---|---|---|
| `T1_01` | 67.3% | 1.2% | 53.2 |
| `R3_01` | 98.9% | 7.0% | 155.5 |
| `SPLIT_01` | 99.4% | 3.1% | 56.2 |
| `TWO_01` | 98.9% | 0.2% | 61.3 |
| `T1_03` | 73.1% | 6.7% | 51.8 |
| `R3_03` | 99.3% | 36.3% | 130.3 |
| `SPLIT_03` | 99.4% | 25.1% | 55.7 |
| `TWO_03` | 98.7% | 5.8% | 73.9 |
| `T1_05` | 77.5% | 18.2% | 48.4 |
| `R3_05` | 99.4% | 64.8% | 102.9 |
| `SPLIT_05` | 99.9% | 49.5% | 51.3 |
| `TWO_05` | 99.0% | 22.5% | 80.1 |
| `T1_10` | 84.1% | 46.9% | 40.0 |
| `R3_10` | 99.8% | 93.1% | 61.7 |
| `SPLIT_10` | 99.9% | 86.5% | 37.1 |
| `TWO_10` | 99.5% | 65.5% | 74.3 |
| `ROW3_E00` | 100.0% | 0.0% | 53.5 |
| `ROW_EXACT` | 100.0% | 0.0% | 17.8 |

| hypothesis | verdict |
|---|---|
| `H1_cascade_always_detects` | **NOT_SUPPORTED** |
| `H2_low_noise_near_exact` | **SUPPORTED** |
| `H3_three_percent_cheap` | **SUPPORTED** |
| `H4_five_percent_bounded` | **SUPPORTED** |
| `H5_cascade_dominates_fixed` | **SUPPORTED** |
| `H6_read_cost_bounded` | **SUPPORTED** |
| `H7_replication` | **NOT_SUPPORTED** |
| `H8_external_review` | **BLOCKED** |

**Verdict: NOT_SUPPORTED** (5 SUPPORTED of the gated hypotheses).
Failed: `H1_cascade_always_detects`, `H7_replication`.

## What the result means

- **The cascade dominates every fixed policy on liveness (H5).** False refusals at 1/3/5/10%:
  cascade 0.2% / 5.8% /
  22.5% / 65.5%, versus
  split-only 3.1% / 25.1% /
  49.5% / 86.5% and
  median-only 7.0% / 36.3% /
  64.8% / 93.1%.
- **The read cost is bounded (H6).** Cascade honest reads are
  61.3 / 73.9 /
  80.1 / 74.3 against
  53.5 for a three-pass row audit (1.1–1.5×).
- **Detection is 98.7–99.5%, not ≥99% (H1 failed).** At 1% noise the cascade detected
  98.9%: the first read can agree by aliasing, and the cascade
  accepts on agreement before it ever re-reads. That is the **inherited aliasing floor** of the
  first partition, and no cascade reorder removes it while keeping the one-read fast path.
- **Tolerance is still a trap.** At 5% noise ±1 detected only 77.5%
  while refusing 18.2%.
- **Not a clean pass.** H1 and H7 (which carries H1) are published as failures. The supported
  result is that the cascade dominates fixed policies on liveness at bounded cost, at a
  measured ~0.5–1.3 point detection price.

## Disclosures

**D1:** the control arm ROW3_E00 was built on the T1 path with tolerance 1, so a one-row group
tolerated every label difference and the control reported 0% detection. The controls are now
exact (tolerance 0). No policy arm, world, panel, certificate, rate, draw count or threshold
changed; the first run is preserved as `E342_RUN_REPORT.v1.json` and the policy-arm values are
identical on the re-run (only the two control arms changed).

## Limits

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- label noise is independent per read at a fixed rate; correlated or adversarial noise is out of scope
- the counter is otherwise exact; reading a group or a row costs one label read
- the cascade order (read, median, split) and its three reads are fixed before the run
- 100 Monte Carlo draws per certificate and arm; rates carry 1-3 point sampling error
- certificates are greedy-minimal; group size 8 and repetition 3 are fixed in advance
- one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; same team wrote worlds, learner, noise model and verifier
- no third-party audit; not general intelligence; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## Evidence

- Bundle: `artifacts/e342/bundle/`; public `https://clawx.click/evidence/e342-adaptive-cascade-2026-11-26/`
- Standalone verifier `verify_e342_offline.py` (stdlib + `cryptography`, imports no CAIN code)
- Raw rows, per-arm accept rates and label reads, chain, manifest, Merkle root, salt reveal.
