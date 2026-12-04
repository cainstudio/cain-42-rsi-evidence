# E330 — Final report: Live Organism State Attestation (LOSA)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: LIVE_STATE_ATTESTATION_SUPPORTED.** The AGI–RSI heartbeat feed is one source. The live
cluster, the signed evidence log, the OMEGA seal index and the RSI claim ledger are independent
sources. E330 defines a canonical live-state record with a monotonic heartbeat, an append-only
SHA-256 chain and a state digest, and a fail-closed verifier that ACCEPTs a feed only when it is
fresh, monotonic, chain-intact, internally consistent and equal to every independent source. A
null source is never coerced to zero.

| quantity | result |
|---|---|
| rows (2 salts x 4 worlds x 24 scenarios) | **192** |
| benign feeds accepted | **32/32** (false alarms **0**) |
| attack feeds rejected | **160/160** |
| rejected attacks with the expected typed reason | **160/160** (100.0%) |
| chain / order / truncation / duplicate classes detected | **64/64** |
| cross-source divergence classes detected | **40/40** |
| null-masking and schema-loss classes detected | **16/16** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_benign_accepted | **SUPPORTED** |
| H2_attacks_rejected | **SUPPORTED** |
| H3_typed_reason | **SUPPORTED** |
| H4_chain_classes | **SUPPORTED** |
| H5_cross_source_classes | **SUPPORTED** |
| H6_null_and_schema | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **A live number is accepted only with a certificate.** Freshness, monotonicity, the chain and
   the state digest must all hold, and the feed must equal the cluster, the evidence log, the seal
   index and the claim ledger. A stale, future-dated, rolled-back or replayed feed is rejected.
2. **Tamper is rejected, not smoothed over.** A changed series entry, link, head, dropped entry,
   extra entry or rewritten digest is rejected with a typed reason.
3. **A missing source is never a zero.** A required source that is null forces NULL_MASK; the
   feed is not displayed as live.
4. **Cross-source divergence is caught.** A feed that is internally sealed but disagrees with the
   cluster height, evidence tree size, seal count or claim count is rejected.
5. **Benign variation is accepted.** A normal beat, an idle beat, an optional null field and a
   feed inside its TTL all pass with zero false alarms.
6. **Replication** repeats the benign/attack result on the second committed salt.

## What this does not show

This is a constructed contract test. The faults are designed, not found by an optimal adversary;
the sources are modelled from one host; and the engine source is withheld under the IP rule, so
the bundle verifier checks the recorded attestation certificates and the decision rule, not a
re-execution. It is a safety result for the live surface, not a proof of intelligence or of the
honesty of the sources.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 192 rows
with their feeds, sources, anchors, checks and reasons, the row chain, the manifest and the
standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
