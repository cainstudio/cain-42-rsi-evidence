# E363-A — The Self-Healing Colony

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: SELF_HEALING_COLONY_SUPPORTED**

An adaptive Byzantine coalition that sees the learner's surviving hypothesis set is absorbed while a
strict majority of honest oracles holds: 2-of-3 with one adaptive liar **22/24**,
3-of-5 with two **23/24**, 0 false accepts. It breaks a lost quorum:
2-of-3 with two **0/24**, 3-of-5 with three **0/24**.
A small independent anchor attributes the liars and repairs it: **22/24**
and **22/24**, 0 false accepts, at
**3.75 / 3.83**
anchor queries. A captured anchor inverts attribution (**23/24**
and **24/24**), verifying 0/24. 0 model calls.

Limits: constructed worlds; designed adaptive coalition; truthful-by-construction anchor; external
reviewer NOT OBTAINED. The claim is scoped to governed collective correctness under Byzantine error,
conditional on an independent audit majority.
