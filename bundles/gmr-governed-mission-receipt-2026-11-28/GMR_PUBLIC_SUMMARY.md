# GMR — One receipt for a whole governed RSI mission

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `GOVERNED_MISSION_RECEIPT_SUPPORTED`** (preregistered, sealed, two committed salts).

Three generations of verified reuse run over **one governed shared memory**: eight agents'
worth of work, three signed colony votes, nine capability measurements, one signed mission
receipt. Capability on held-out tasks (**24 tasks per length per generation, both salts**):

| length | gen 0 | gen 1 | gen 2 |
|---|---|---|---|
| 4 primitives | 24/24 | 24/24 | 24/24 |
| 8 primitives | 0/24 | 24/24 | 24/24 |
| **12 primitives** | **0/24** | **0/24** | **24/24** |

The library doubles the reachable composition length per generation. The mission receipt
binds every step — and the attack table is the point:

- **9/9** tampering classes rejected by the full verifier on **both salts**:
  truncate the tail, drop a middle step, reorder, substitute a detail, flip a vote, change an
  action commit, replay a step from another mission, forge a signature, alter the declared plan.
- A **chain-only** verifier accepts exactly two of them: **a truncated tail** and **an altered
  declared plan length**. A hash chain cannot see a missing tail; a pinned plan and head can.
- **42** false records admitted by the unverified arm; it loses
  **4** sealed tasks at 12 primitives. The verified arm admits none.
- The isolated arm reaches **2/24** at 12 primitives; the frozen arm **0**.
- Receipt verification costs **76** checks against
  **152,921** re-execution operations
  (**0.050%**).

**The law:** a campaign needs a receipt, and a receipt needs a pinned plan. Signatures and a
hash chain stop substitution and reordering; only a declared length plus a pinned head stop
omission and truncation.

**0 model calls, $0 API.** External reviewer **NOT OBTAINED**.
