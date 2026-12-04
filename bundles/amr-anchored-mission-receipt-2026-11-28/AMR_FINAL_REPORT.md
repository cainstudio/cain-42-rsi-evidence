# AMR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**ANCHORED_SCOPED_RECEIPT_SUPPORTED** (preregistered). Anchors: 966444 and
966452 (`NOTARIZED`). Scoped verifier: 11/11 rejected on both salts.
Signature+chain verifier: accepts exactly `truncate_tail`, `alter_plan_length`,
`delegate_out_of_scope`, `delegate_after_epoch`.

## Hypotheses

- **H1_live_anchor**: SUPPORTED
- **H2_scoped_authority**: SUPPORTED
- **H3_cross_host**: SUPPORTED
- **H4_campaign_bound**: SUPPORTED
- **H5_governance**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## The attack table

| class | scoped verifier | signature+chain |
|---|---|---|
| truncate_tail | rejected | ACCEPTED |
| drop_middle | rejected | rejected |
| reorder_steps | rejected | rejected |
| substitute_step_detail | rejected | rejected |
| flip_vote_outcome | rejected | rejected |
| change_action_commit | rejected | rejected |
| replay_step_from_other_mission | rejected | rejected |
| forge_step_signature | rejected | rejected |
| alter_plan_length | rejected | ACCEPTED |
| delegate_out_of_scope | rejected | ACCEPTED |
| delegate_after_epoch | rejected | ACCEPTED |

## Cross-host

- machine-id `dc1d323a8bd14fd0bdbe3aeb992df5fa`, host `vultr`,
  exit 0, heads identical.

## Evidence

- Bundle: <https://clawx.click/evidence/amr-anchored-mission-receipt-2026-11-28/>
- Auditor: `verify_amr_offline.py` (imports no CAIN code; re-verifies both receipts, both anchors
  with the shipped Quorum-QaaS verifier, the nine reconstructible attacks, the two delegated-key
  forgeries, the campaign rows and every hypothesis)
- Generated: 2026-11-28T13:06:10Z

## Limits

- Constructed permutation algebra; deterministic, not LLM agents.
- The anchor is the live Quorum-QaaS on cain-mr-03 (vendor-operated, one admin domain); it orders and commits the digest, it does not prove the receipt's contents.
- The cross-host check is a second machine in the same administrative domain, not an independent witness.
- The eleven attack classes are designed; the delegated-key attacker holds exactly one scoped key and no root key.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
