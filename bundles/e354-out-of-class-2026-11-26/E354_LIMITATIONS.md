# E354 — Limitations

- constructed exact-length DNF worlds (E306/E272 generator, two-literal terms, one negated literal); the E306 world/grammar helpers are pinned by SHA-256
- the declared class is enumerated exhaustively (6,232 rules for K=2; 219,144 for K=3), not sampled
- the certificate is the best-of-5 greedy hitting set; in-class completeness is checked by the minimum margin
- a one-row drift is the truth with one input row's value flipped; it is not expressible in the two-literal-term grammar (a minimal out-of-class change)
- a two-row drift flips two rows; detection is the probability any of m rows hits them, exactly
- detection is an information-theoretic probability for a uniformly placed m-row check, not a measured auditor acceptance rate
- rows are a design cost, not money or latency; one host; 0 model calls; $0 API; 0 weights trained
- engine source is withheld from the public bundle; the standalone verifier recomputes every summary, hypothesis and the verdict from the raw rows (record-level, no re-execution)
- external reviewer NOT OBTAINED; the same team wrote the worlds, class, drift model and verifier; no third-party audit; not general intelligence
