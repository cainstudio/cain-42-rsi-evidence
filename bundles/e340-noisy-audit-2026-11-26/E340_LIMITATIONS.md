# E340 limitations

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- label noise is independent per queried label at a fixed rate; a correlated, adversarial or biased counter is out of scope
- the counter is otherwise exact; money, latency and privacy budget per query are not priced
- tolerance t accepts any group whose count differs by at most t; the audit rejects on the first group beyond tolerance
- 100 Monte Carlo draws per certificate and arm; rates are estimates with sampling error of order 1-3 points
- certificates are greedy-minimal; group sizes and repetition counts are fixed in advance
- one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; same team wrote worlds, learner, noise model and verifier
- no third-party audit; not general intelligence; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
