# E341 — Re-reading and splitting under a noisy label oracle

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

E340 showed a static count tolerance buys liveness at a detection price. Can an error-correcting
policy do better? Re-reading a group should outvote a noise-induced count error while a true
mismatch survives; splitting a flagged group to its rows should resolve it. Which restores
**detection**, which restores **liveness**, and what do the label reads cost?

## Design (frozen before any sealed world)

- E306 exact-length DNF worlds (A 8/3/3, B 9/4/3), panels `honest3`/`two_decoy3`, fresh
  committed salts; 48 identifications; each accepted claim reduced to the E306 certificate.
- 1% and 5% independent per-read label noise at group 8. Policies: zero tolerance; ±1
  tolerance; three-read median at tolerance 0; selective re-read (one read, two more only on
  disagreement); split-on-mismatch (audit the flagged group's rows individually).
- **100 Monte Carlo draws** per certificate and arm; label reads counted. 0 model calls, $0 API.
- Thresholds calibrated on the published E338 rows (disclosed); fresh salts and worlds here.

## Measured (48 runs; mean certificate 17.31 rows)

| arm | detection | false refusal | mean label reads (honest) |
|---|---|---|---|
| `G8_T0_E01` | 99.5% | 41.0% | 40.9 |
| `G8_T1_E01` | 66.9% | 0.8% | 51.3 |
| `G8_R3_E01` | 99.5% | 6.0% | 150.6 |
| `G8_SEL_E01` | 99.2% | 4.2% | 57.7 |
| `G8_SPLIT_E01` | 99.7% | 3.5% | 54.1 |
| `G8_T0_E05` | 99.8% | 89.5% | 23.0 |
| `G8_T1_E05` | 77.6% | 16.4% | 47.5 |
| `G8_R3_E05` | 99.7% | 61.0% | 103.6 |
| `G8_SEL_E05` | 99.6% | 48.9% | 61.3 |
| `G8_SPLIT_E05` | 99.8% | 49.4% | 50.1 |
| `ROW_EXACT` | 100.0% | 0.0% | 17.2 |

| hypothesis | verdict |
|---|---|
| `H1_static_tolerance_tradeoff_replicates` | **SUPPORTED** |
| `H2_reread_restores_detection_not_liveness` | **SUPPORTED** |
| `H3_low_noise_reread_wins` | **SUPPORTED** |
| `H4_selective_re_read_is_cheap` | **SUPPORTED** |
| `H5_tolerance_hides_at_low_noise` | **SUPPORTED** |
| `H6_split_beats_reread_at_high_noise` | **SUPPORTED** |
| `H7_replication` | **SUPPORTED** |
| `H8_external_review` | **BLOCKED** |

**Verdict: REREAD_BOUNDARY_SUPPORTED** (7 SUPPORTED of the gated hypotheses).
No gated hypothesis failed.

## What the result means

- **At 1% noise, re-reading is the right policy.** Three-read median detected
  99.5% at 6.0% false
  refusals. Selective re-read matched it (99.2% detection,
  4.2% refusals) using **38%**
  of the full re-read's label reads (57.7 vs
  150.6).
- **Static tolerance is a detection trap even at 1% noise.** ±1 tolerance refused almost
  nothing (0.8%) but detected only
  66.9% — it hid a third of the wrong rules.
- **At 5% noise re-reading restores detection but not liveness.** Three-read median detected
  99.7% and still refused 61.0%
  of true claims: the median of a wide group's noisy counts is still wrong often.
- **Splitting helps most at high noise, and is still expensive.** Split-on-mismatch detected
  99.8% and refused 49.4%
  (−11.6
  points versus re-reading), but nearly half of true claims are still refused. With a 5% noisy
  verifier there is no cheap group-level rescue.
- **Practical rule:** re-read when the counter is nearly exact; split when it is not; never
  paper over noise with a tolerance, because the tolerance hides exactly the near-miss rules
  the audit exists to catch.

## Disclosures

No deviation: the first launch completed. Thresholds were calibrated on the published E338
rows (disclosed in the preregistration).

## Limits

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- label noise is independent per read at a fixed rate; correlated or adversarial noise is out of scope
- the counter is otherwise exact; reading a group or a row costs one label read
- three-read median and split-on-mismatch are fixed policies chosen before the run
- 100 Monte Carlo draws per certificate and arm; rates carry 1-3 point sampling error
- certificates are greedy-minimal; group size 8 and repetition 3 are fixed in advance
- one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; same team wrote worlds, learner, noise model and verifier
- no third-party audit; not general intelligence; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## Evidence

- Bundle: `artifacts/e341/bundle/`; public `https://clawx.click/evidence/e341-reread-split-2026-11-26/`
- Standalone verifier `verify_e341_offline.py` (stdlib + `cryptography`, imports no CAIN code)
- Raw rows, per-arm accept rates and label reads, chain, manifest, Merkle root, salt reveal.
