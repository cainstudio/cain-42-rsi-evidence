# OMR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**OPERATIONAL_MISSION_RECEIPT_SUPPORTED**. Live missions with anchors 967632 /
967643 (`NOTARIZED`); 13/13 attacks rejected by the operational
verifier; signature+chain accepts exactly six.

## Hypotheses

- **H1_live_gate_binding**: SUPPORTED
- **H2_operational_verifier**: SUPPORTED
- **H3_live_anchor**: SUPPORTED
- **H4_cross_host**: SUPPORTED
- **H5_governance**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## Attack table

| class | operational | signature+chain |
|---|---|---|
| truncate_tail | rejected | ACCEPTED |
| drop_middle | rejected | rejected |
| reorder_steps | rejected | rejected |
| substitute_step_detail | rejected | rejected |
| flip_verdict | rejected | rejected |
| change_decision_id | rejected | rejected |
| replay_step_from_other_mission | rejected | rejected |
| forge_step_signature | rejected | rejected |
| alter_plan_length | rejected | ACCEPTED |
| delegate_out_of_scope | rejected | ACCEPTED |
| delegate_after_epoch | rejected | ACCEPTED |
| fabricated_seal | rejected | ACCEPTED |
| swapped_seal | rejected | ACCEPTED |

## Evidence

- Bundle: <https://clawx.click/evidence/omr-operational-mission-receipt-2026-11-28/>
- Auditor: `verify_omr_offline.py` (imports no CAIN code; verifies every seal against the gateway
  key, both receipts, both anchors, nine reconstructible attacks, two delegated forgeries, two
  seal substitutions, the run nonce and every hypothesis)
- Generated: 2026-11-28T13:26:17Z

## Limits

- The decisions are live gateway decisions; the campaign itself is six published scenarios, not a random sample.
- A seal proves what the gateway decided and that it is bound to this step; it does not prove the decision was wise.
- The anchor is the vendor-operated Quorum-QaaS on cain-mr-03 in one administrative domain.
- The cross-host check is a second machine in the same administrative domain.
- The attacker holds the receipt's delegated key and can read the seals; the gateway's decision key is out of reach.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
