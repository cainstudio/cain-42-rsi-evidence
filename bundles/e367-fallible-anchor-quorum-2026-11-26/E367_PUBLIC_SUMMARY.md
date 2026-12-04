# E367 — The Fallible Anchor Quorum

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: FALLIBLE_ANCHOR_QUORUM_SUPPORTED**

The self-healing colony's repair anchor is itself a colony, and the same Byzantine law governs it.
A truthful anchor repairs **21/24** and **21/24**;
a 2-of-3 anchor with one liar still repairs **23/24** and
**19/24**; a 3-of-5 anchor with two colluders repairs
**23/24** and **22/24**. A lost anchor
quorum cannot repair: 2-of-3 with two colluders **0/24**, 3-of-5 with three **0/24**. Across 360 repair
decisions there were **0 false accepts** — the failure is liveness, not soundness. 0 model calls.

Limits: constructed worlds; designed data coalition; static 20% anchor liars; uniform audit and
attribution sample; external reviewer NOT OBTAINED. The claim is scoped to governed collective
correctness under Byzantine error, conditional on an independent majority at every layer.
