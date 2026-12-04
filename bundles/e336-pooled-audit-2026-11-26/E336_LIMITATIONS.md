# E336 limitations

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- the auditor is truthful by construction and returns an exact count; a lying or noisy counter is out of scope
- the count is free (one oracle call per group); money, latency and privacy budget per query are not priced
- certificates are greedy-minimal, not guaranteed minimum; a cap or budget stop fails closed
- group sizes are fixed at 2/4/8/16; the last group may be partial
- one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; same team wrote worlds, learner, grouping schemes and verifier
- no third-party audit; not general intelligence; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
