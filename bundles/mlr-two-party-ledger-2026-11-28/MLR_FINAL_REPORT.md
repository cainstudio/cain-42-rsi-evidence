# MLR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**TWO_PARTY_LEDGER_SUPPORTED**. Anchors 968369 / 968374.
Two-party verifier: 12/12 rejected, both tenants. Operator-only verifier misses six rewrite classes.

## Hypotheses

- **H1_two_party_completeness**: SUPPORTED
- **H2_attack_suite**: SUPPORTED
- **H3_live_anchor**: SUPPORTED
- **H4_cross_host**: SUPPORTED
- **H5_governance**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## Attack table (tenant acme)

| class | two-party | operator-only |
|---|---|---|
| drop_middle_mission | rejected | ACCEPTED |
| drop_tail_and_redeclare | rejected | ACCEPTED |
| reorder_missions | rejected | ACCEPTED |
| substitute_mission | rejected | ACCEPTED |
| replay_mission_from_other_tenant | rejected | ACCEPTED |
| invent_unacked_mission | rejected | ACCEPTED |
| alter_declared_count | rejected | rejected |
| truncate_ledger_tail | rejected | rejected |
| forge_entry_signature | rejected | rejected |
| tamper_inner_receipt | rejected | rejected |
| drop_customer_ack | rejected | rejected |
| mix_other_tenant_entry | rejected | rejected |

## Evidence

- Bundle: <https://clawx.click/evidence/mlr-two-party-ledger-2026-11-28/> · auditor `verify_mlr_offline.py` (no CAIN imports)
- Generated: 2026-11-28T13:39:08Z

## Limits

- Constructed permutation campaigns behind each mission; deterministic, not LLM agents.
- The customer key is study-generated; the study shows the mechanism, not a real customer relationship.
- The operator is modelled as able to rewrite and re-sign its own ledger, but not the customer's acks.
- The anchor is the vendor-operated Quorum-QaaS on cain-mr-03 in one administrative domain.
- The cross-host check is a second machine in the same administrative domain.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
