# KSR-5B limitations
- 17 paired tasks (budget stop before the 18th); MDE80 is 0.15 (vs G0) and 0.32 (vs BLIND2). Effects smaller than that are not ruled out.
- One model (claude-haiku-4-5-20251001), one prompt per arm, max_tokens=700; 6 of 17 witness replies were truncated (D1).
- The six families were written by people; they are disjoint from the operator witness library, not from human authors.
- The endpoint is visible + hidden test pass in a sandbox; FALSEWORK/PROOFLOOP/KEYSTONE gates were not part of the endpoint.
- Costs are computed from returned token counts at list price, not provider billing.
- Same team, one host, external reproduction 0.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
