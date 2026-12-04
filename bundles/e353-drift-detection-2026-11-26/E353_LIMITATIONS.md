# E353 — Limitations

- constructed exact-length DNF worlds (E306/E272 generator, two-literal terms, one negated literal); the E306 world/grammar helpers are pinned by SHA-256
- the declared class is enumerated exhaustively (6,232 rules for K=2; 219,144 for K=3), not sampled
- the certificate is the best-of-5 greedy hitting set (E343/E346's arm); soundness is checked by the minimum margin over every wrong rule
- a random lease is modelled as L distinct uniformly random rows from the 256; a real deployment may sample with replacement or by a policy
- drift is a change to another rule of the declared class; a drift outside the class or a truth-preserving rewrite is not modelled
- detection probabilities are exact hypergeometric quantities, not simulations
- rows are a design cost, not money or latency; one host; 0 model calls; $0 API; 0 weights trained
- engine source is withheld from the public bundle; the standalone verifier recomputes every summary, hypothesis and the verdict from the raw rows (record-level, no re-execution)
- external reviewer NOT OBTAINED; the same team wrote the worlds, class, lease model and verifier; no third-party audit; not general intelligence
