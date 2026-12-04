# CLR limitations (do not override)

- **Constructed? No — but not a customer workload.** The stream is this host's own Traefik HTTP log for 15 days (2026-11-14..28), sampled 15/1000 by a salt-derived arithmetic rule. It is real operational traffic, **not customer data**, and not a third party's dataset.
- **The gain is pooling, not intelligence.** H2 verified: the governed memory's merged counts equal a single pooled learner's counts on every day, both salts. VERIFIED and POOLED are numerically identical (0.651403 both salts 1; 0.661993 salt 2). PRIVATE is four agents each holding one quarter of the data. There is no claim that a governed memory learns better than a pooled learner.
- **Retention is a count-table effect.** Keeping every day's admitted counts beats keeping only the latest day and beats recency weighting, because the back-off table keeps older keys. It is retention of observations, not a learned skill.
- **The predictor is fixed.** A back-off count table with `MIN_SUPPORT=3`; no weights are trained, no model is called. The study measures memory policy, not model quality.
- **One host, one SQLite file, one tenant.** The boundary is the production MCPGate interceptor in-process on loopback, not the deployed cluster.
- **Poison is a declared weak adversary**: 20 keys per back-off level labelled with 500 flipped counts; not an optimal adversary.
- **No external reviewer.** External review **NOT OBTAINED**. Same team wrote the study and the auditor.
- **Salts are revealed** for verification; a live deployment must keep its sampling salt secret.
- 0 model calls, $0 API. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**