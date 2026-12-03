# E440-V — The price of verification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `VERIFICATION_PRICE_MAPPED`.**

At a fixed 480-trial budget, free verification keeps the exact policy **8/8** and rejects the poison. The poisoned learner adopts trust1 and its true regret is **13,894** at **1/8** accuracy. As verification costs trials, the curve holds at cost 1/4/8 and breaks at **16**: **6/8**, regret **4,010**, budget **493**. **The admission check has a price, and the price is measurable.**

## Limits
Constructed 8-cell bandit; deterministic, not LLM agents; verification cost is extra trials on first use; utilities are frontier values, not latency or money; 0 model calls; external reviewer NOT OBTAINED; not general RSI.
