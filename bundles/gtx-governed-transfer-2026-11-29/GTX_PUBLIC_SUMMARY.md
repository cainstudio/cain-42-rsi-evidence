# GTX — governed transfer across real hosts

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict `GOVERNED_TRANSFER_SUPPORTED`** · auditor 37/37 · tamper suite included.

Agents on **seven real hosts** learn an HTTP-error predictor and write their learned weights into **one signed, hash-chained memory**. An agent on an **eighth, held-out host on a later day** uses only the verified shared weights as a prior.

- **Transfer:** SHARED beats SCRATCH at n=16/64 on all **8/8** targets (primary); paired 95% CI lower bound **0.0851**.
- **Beats the single best source:** CI lower bound **0.0501**.
- **Negative transfer is real:** a wrong (negated) prior is worse than scratch at n=16 (CI lower **0.2274**).
- **The poison is rejected:** the forged entry never enters the prior; trusting it costs **0.3127** log-loss at n=16.
- **Replicated** on an earlier pair of days.

Real operational traffic, **not customer data**. Eight virtual hosts on one Traefik instance, not eight organisations. Fixed logistic learner, 0 model calls. External reviewer **NOT OBTAINED**. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**