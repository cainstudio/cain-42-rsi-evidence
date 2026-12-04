# E448-N — Verification without re-execution

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `RECEIPT_NOT_REEXECUTION_SUPPORTED`.** Every audit study in this line assumed a record can be verified by
re-running the action. For a live, side-effecting decision that is false: a second call is a **new
decision**.

- **6/6** re-executions produced a **different decision id** (and a new seal).
- **0** verdict changes were observed; both rounds are recorded verbatim.
- **6/6** round-A receipts returned **VALID** on two independent checks —
  stable without re-running anything.
- **6/6** tampered seals were rejected (`INVALID_SIGNATURE`).
- **6/6** seals report `authorizes=false`.

**The law:** verify the **receipt**, not a re-execution. A re-run cannot validate a past decision —
it makes a new one. The signed receipt is the only object that can be checked without repeating the
side effect.
