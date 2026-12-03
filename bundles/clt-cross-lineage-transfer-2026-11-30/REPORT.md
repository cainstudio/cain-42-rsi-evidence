# CLT-1 — cross-lineage discovery transfer

Verdict: `CROSS_LINEAGE_TRANSFER_PARTIAL` (5/7 hypotheses).

## What was tested

Lineage A discovers a parity macro from XOR/AND, a separate verifier recomputes it against an immutable specification, and lineage B (monotone: AND/OR/majority) reproduces it and composes it with its own primitive into maj3(parity3, x3, x4), a target neither alphabet can express alone.

## Sealed result (mean sealed accuracy)

- B alone: **0.744** (primary) / **0.747** (replication)
- B with the verified macro: **0.947** / **0.939**
- B trusting an unverified false macro: **0.759** / **0.743**
- A alone on the joint target: **0.734** / **0.732**

## Hypotheses

- H1_verified_beats_alone: PASS
- H2_separation: FAIL
- H3_poison_no_gain: PASS
- H4_verifier_discriminates: PASS
- H5_persistence: PASS
- H6_a_retains_own: FAIL
- H7_verification_cost: PASS

## Result

The transfer works: B with the verified macro beats A's own capability and B's best monotone search by about +0.20 sealed accuracy (CONFIRMED on both salts), and an unverified false macro buys nothing. Two pre-registered gates are missed and are published as misses: B reaches 0.947/0.939, short of the 0.95 separation bar because dev label noise sometimes selects a near-miss atom; and A's own bounded discovery fails to publish in ~2% of worlds, so 'A always retains its macro' is false. H5 is reported with a disclosed defect: the shipped predicate tested exactness to the target rather than replay identity; the stored replay masks match in 100% of worlds and both numbers are published.

Failed gated hypotheses: ['H2_separation', 'H6_a_retains_own'].

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL. No model calls.
