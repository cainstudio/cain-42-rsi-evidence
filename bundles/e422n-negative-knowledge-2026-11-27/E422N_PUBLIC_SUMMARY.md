# E422-N — Negative knowledge under poisoning

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `PARTIAL`.** Multiple agents share one signed, hash-chained memory of
**verified failures**. Sharing a single falsifying row prunes a candidate globally, so the colony
reaches the exact rule in **240.4** units against
**384.0** for four agents with no shared memory
(**37.4% less work**, 12/12 paired wins).
The gain is **efficiency**, not capability: the isolated agents also identify the rule
(12/12), because their four shards cover the input space.

A Byzantine insider can weaponise negative knowledge: an **unverified** false failure against the
truth suppresses it in **0/12** poison worlds
(**denial of capability**). Re-auditing each witness at one row keeps **12/12**
and catches the witness **12/12**. But the full re-audit costs
**30.8%** of the isolated run in the preregistered unit —
**more than the 10% gate** — so H4 is published as NOT_SUPPORTED.

Deferred repair (`neg_capped`: admit, then reproduce the truth with two agents) recovers
**12/12** poison worlds at **104.0**
units, **cheaper** than full re-audit but with a window in which the truth is suppressed —
so H5 is also NOT_SUPPORTED as written.

- **288** episodes, 2 committed salts, **0 model calls**, every chain valid.
- **Real 4-process drill:** 4 separate OS processes share one governed SQLite memory;
  **96** distinct PIDs, chain valid, outcome identical to the in-process protocol.
