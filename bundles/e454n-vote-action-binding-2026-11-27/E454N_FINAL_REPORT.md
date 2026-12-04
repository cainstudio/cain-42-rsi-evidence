# E454-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**VOTE_ACTION_BINDING_SUPPORTED.** 8/8 live bindings; 40/40
attacks rejected; 8/8 `authorizes=false`; eight live seals
(OMEGA-000000696, OMEGA-000000697, OMEGA-000000698, OMEGA-000000699, OMEGA-000000700, OMEGA-000000701, OMEGA-000000702, OMEGA-000000703).

## Evidence

- Bundle: <https://clawx.click/evidence/e454n-vote-action-binding-2026-11-27/>
- Auditor: `verify_e454n_offline.py`
- Generated: 2026-11-27T22:38:55Z

## Limits

- Live integration: eight decisions were requested from cainstudio.online at run time; the recorded rows are the evidence and the verifier checks the record, not a re-fetch.
- The vote is a study vote (all accept, except every fourth record all reject); it is not a production governance vote.
- The binding links the vote to the recorded seal fields; it does not re-verify the seal signature offline.
- Five attack shapes are tested; key substitution and clock attacks are not.
- This is not a security audit and does not show the gateway is unbreakable.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
