# E342 limitations

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- label noise is independent per read at a fixed rate; correlated or adversarial noise is out of scope
- the counter is otherwise exact; reading a group or a row costs one label read
- the cascade order (read, median, split) and its three reads are fixed before the run
- 100 Monte Carlo draws per certificate and arm; rates carry 1-3 point sampling error
- certificates are greedy-minimal; group size 8 and repetition 3 are fixed in advance
- one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; same team wrote worlds, learner, noise model and verifier
- no third-party audit; not general intelligence; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
