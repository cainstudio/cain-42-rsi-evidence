# MLR — The two-party mission ledger

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `TWO_PARTY_LEDGER_SUPPORTED`.**

A receipt proves one mission. A ledger proves the history. MLR closes the operator's oldest
escape: **drop a mission and re-declare a smaller history**. Completeness is checked against the
**customer's own acknowledgements**, not the operator's count.

Two tenants, three missions each, a real two-generation campaign behind every mission.

- **12/12** attack classes rejected by the two-party verifier, both tenants.
- An **operator-only** verifier still accepts **six** rewrites — drop a mission, drop the tail and
  re-declare, reorder, substitute another tenant's mission, replay one, invent one — because it has
  no customer evidence to compare against.
- Both ledger roots **notarized by the live quorum** (`968369` /
  `968374`) and re-verified offline.
- A **second host** (`dc1d323a8bd1…`) re-verified both ledgers and both
  anchors and returned the same heads.

**The law:** completeness is a property of the **counterparty's evidence**, not the operator's
promise. A chain cannot see a mission that was never written; a customer's signed acknowledgment can.
