# E448-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**RECEIPT_NOT_REEXECUTION_SUPPORTED.** Six live decisions, requested twice: 6/6 different ids;
6/6 receipts VALID on two checks; 6/6 tampered seals
rejected; 6/6 `authorizes=false`; 0 verdict changes.

## Evidence

- Bundle: <https://clawx.click/evidence/e448n-receipt-not-reexecution-2026-11-27/>
- Auditor: `verify_e448n_offline.py`
- Generated: 2026-11-27T21:32:09Z

## Limits

- Live integration: decisions were requested from cainstudio.online at run time; the recorded rows are the evidence and the verifier checks the record, not a re-fetch.
- The six scenarios are a sample; a second call may differ in verdict as well as id, and both are recorded.
- The tamper flips the signed verdict field; other mutations are not tested.
- This is not a security audit and does not show the gateway is unbreakable.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
