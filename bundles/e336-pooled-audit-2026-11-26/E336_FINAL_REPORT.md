# E336 — Pooled certificate audits

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Every certificate audit in this line asks a verifier for one row's label. A deployment may
expose only aggregate counts (privacy, cost, or a reporting interface). Can a count-only
verifier still refute a wrong rule — and at what group size does the aggregate hide the error?

## Design (frozen before any sealed world)

- Worlds: E306 exact-length DNF, grammar A (8 features, 3 terms × 3 literals) and B
  (9, 4 × 3), E272 generator pinned by SHA-256.
- Panels: `honest3` and `two_decoy3` (two coherent one-literal decoy liars; the majority
  label is the decoy).
- Cells: 2 salts × 2 grammars × 6 worlds × 2 panels = 48 identifications.
- Each accepted claim is reduced to the E306 greedy-minimal certificate, then audited
  8 ways on the same rows against a truthful count oracle.
- 0 model calls, $0 API, 0 weights trained. Salts committed before the first world.

## Measured (48 runs: 48 accepted, 24 captured, 24 honest)

| arm | detection of captured | false accepts | mean count queries | honest acceptance |
|---|---|---|---|---|
| `ROW` | 100.0% | 0 | 17.42 | 100.0% |
| `G2_RAN` | 100.0% | 0 | 8.96 | 100.0% |
| `G4_RAN` | 100.0% | 0 | 4.75 | 100.0% |
| `G8_RAN` | 91.7% | 2 | 2.58 | 100.0% |
| `G16_RAN` | 83.3% | 4 | 1.58 | 100.0% |
| `G2_ADJ` | 100.0% | 0 | 8.96 | 100.0% |
| `G2_MIX` | 100.0% | 0 | 8.96 | 100.0% |
| `G8_MIX` | 95.8% | 1 | 2.58 | 100.0% |

Mean certificate size **17.46** rows.

| hypothesis | verdict |
|---|---|
| `H1_row_audit_exact` | **SUPPORTED** |
| `H2_pair_retains_detection` | **SUPPORTED** |
| `H3_monotone_aliasing` | **SUPPORTED** |
| `H4_large_group_unsound` | **NOT_SUPPORTED** |
| `H5_balanced_pairs_worse` | **NOT_SUPPORTED** |
| `H6_pair_zero_false_accept` | **SUPPORTED** |
| `H7_replication` | **SUPPORTED** |
| `H8_external_review` | **BLOCKED** |

**Verdict: NOT_SUPPORTED** (5 SUPPORTED of the gated hypotheses).
Failed: `H4_large_group_unsound`, `H5_balanced_pairs_worse`.

## What the result means

- Pair aggregation is the practical frontier on this class: **100.0%**
  detection of wrong rules at **8.96** count queries instead of
  **17.42** row queries (about half), with **0**
  false accepts.
- Wider groups alias: group 8 keeps 91.7% and group 16
  83.3%. At group 16, 4 of
  24 wrong rules were accepted by the aggregate.
- The failure is not controllable by the claimed rule: grouping rows to balance the claimed
  prediction (`G2_MIX`, `G8_MIX`) gave **100.0%** and
  **95.8%** detection, i.e. no worse than random grouping.
  Aliasing is a property of the world's lie set against the partition, not of the claim's
  polarity. That is why H5 (balanced grouping is worse) is **NOT_SUPPORTED**.
- H4 (group 16 accepts ≥25% on both salts) is **NOT_SUPPORTED**: primary
  8.3%, replication
  25.0%. Aliasing is real but
  rarer than the preregistered threshold.

## Disclosures

- **D1 (deviation):** the first launch crashed while summarising the primary salt on a
  reporting-only wiring bug (the per-arm row count was read from a list the stored row did
  not keep). No report was written. The capture-time count replaced it; no world, panel,
  certificate, arm, grouping or threshold changed.
- **Analysis correction:** the as-shipped H1 predicate used the accept counter where the
  refusal counter was intended and reported NOT_SUPPORTED. On the same raw rows all 24
  honest certificates were accepted and all 24 captured certificates rejected; H1 is
  SUPPORTED. The verdict remains **NOT_SUPPORTED** because H4 and H5 fail independently.
  Both the as-shipped run report and the correction are in the bundle.

## Limits

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- the auditor is truthful by construction and returns an exact count; a lying or noisy counter is out of scope
- the count is free (one oracle call per group); money, latency and privacy budget per query are not priced
- certificates are greedy-minimal, not guaranteed minimum; a cap or budget stop fails closed
- group sizes are fixed at 2/4/8/16; the last group may be partial
- one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; same team wrote worlds, learner, grouping schemes and verifier
- no third-party audit; not general intelligence; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## Evidence

- Bundle: `artifacts/e336/bundle/`, public `https://clawx.click/evidence/e336-pooled-audit-2026-11-26/`
- Standalone verifier: `verify_e336_offline.py` (stdlib + `cryptography`, imports no CAIN code)
- Raw rows, chain, manifest signature, Merkle root and salt reveal are in the bundle.
