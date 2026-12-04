# E401 — final report

**EPOCH_KEY_CONTINUITY_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T20:13:46Z at `4d08660ff77d234b5df97825e4d465241d2be25c`. 24 sealed stores, 8 development stores.

## The law

A key rotation is a trust boundary: without a transition signed by both the old and the new key, the next epoch is unproven. A linked transition restores continuity; revoking the old key is what stops it from signing new epochs. Rotation without revocation proves continuity but leaves the old key able to forge.

## Result

| policy | transitions | full chain | old-key rejected | 1-sig rejected | stripped rejected |
|---|---|---|---|---|---|
| NO_ROTATION | 0 | yes | 0% | 0% | 0% |
| NO_LINK | 2 | no | 0% | 0% | 0% |
| LINKED | 2 | yes | 0% | 100% | 100% |
| LINKED_REVOKE | 2 | yes | 100% | 100% | 100% |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_no_rotation_is_forgeable | SUPPORTED | a single key verifies the chain but accepts a forged epoch (0 rejection) in 12/12 instances |
| H2_rotation_without_link_breaks | SUPPORTED | rotation without a transition breaks continuity at both boundaries in 12/12 instances |
| H3_linked_rotation_verifies | SUPPORTED | a transition signed by both keys (2 transitions) verifies all 12 epochs in 12/12 instances |
| H4_revocation_stops_the_old_key | SUPPORTED | only the revoked policy rejects an epoch signed by the old key after rotation, in 12/12 instances |
| H5_partial_transitions_rejected | SUPPORTED | a one-signature transition and a stripped transition are rejected in 12/12 instances |
| H8_dev_selection | SUPPORTED | development-only selection chose LINKED_REVOKE; on the sealed set it has a full chain, rejects the old key and uses the fewest transitions in 12/12 instances |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_no_rotation_is_forgeable=SUPPORTED; H2_rotation_without_link_breaks=SUPPORTED; H3_linked_rotation_verifies=SUPPORTED; H4_revocation_stops_the_old_key=SUPPORTED; H5_partial_transitions_rejected=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **LINKED_REVOKE** — full chain and old-key rejected at the fewest transitions.

| policy | transitions | full chain | old key rejected |
|---|---|---|---|
| NO_ROTATION | 0 | True | False |
| NO_LINK | 2 | False | False |
| LINKED | 2 | True | False |
| LINKED_REVOKE | 2 | True | True |

## Replication

Replication verdict: **SUPPORTED**.
- H1_no_rotation_is_forgeable: **SUPPORTED** — a single key verifies the chain but accepts a forged epoch (0 rejection) in 12/12 instances
- H2_rotation_without_link_breaks: **SUPPORTED** — rotation without a transition breaks continuity at both boundaries in 12/12 instances
- H3_linked_rotation_verifies: **SUPPORTED** — a transition signed by both keys (2 transitions) verifies all 12 epochs in 12/12 instances
- H4_revocation_stops_the_old_key: **SUPPORTED** — only the revoked policy rejects an epoch signed by the old key after rotation, in 12/12 instances
- H5_partial_transitions_rejected: **SUPPORTED** — a one-signature transition and a stripped transition are rejected in 12/12 instances
- H8_dev_selection: **SUPPORTED** — development-only selection chose LINKED_REVOKE; on the sealed set it has a full chain, rejects the old key and uses the fewest transitions in 12/12 instances

## Limits

- a design-property table over constructed stores on one host; signatures and roots are modelled
- three keys and two rotations only; rotation on compromise is not modelled
- the reader knows the initial key out of band; a real deployment needs a pinned root of trust
- revocation is a policy check, not a distributed revocation service
- every value is exact; no network or key-service latency is priced
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld; the standalone verifier recomputes every cell and the verdict
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
