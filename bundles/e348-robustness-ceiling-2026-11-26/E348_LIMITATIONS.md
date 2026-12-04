# E348 — Limitations

- constructed exact-length DNF worlds (E306/E272 generator, two-literal terms, one negated literal); the E306 world/grammar helpers are pinned by SHA-256
- the declared class is enumerated exhaustively (6,232 rules for K=2; 219,144 for K=3), not sampled
- the minimum certificate is the best-of-5 greedy hitting set (the E343 arm); E346 showed it is close to the exact optimum but this run does not re-solve the ILP
- detection is modelled as independent per-row read noise: a decoy with margin m is caught with probability 1-(1-eps)^m; correlated or adversarial read errors are not tested
- augmentation is greedy (one row per step) and is not claimed to be the minimum-cost way to reach a margin target
- the class ceiling is the minimum number of rows on which any wrong rule differs from the truth; it is a property of the declared class and the truth
- rows and reads are a design cost, not money or latency; one host; 0 model calls; $0 API; 0 weights trained
- engine source is withheld from the public bundle; the standalone verifier recomputes every summary, hypothesis and the verdict from the raw rows (record-level, no re-execution)
- external reviewer NOT OBTAINED; the same team wrote the worlds, class, augmentation and verifier; no third-party audit; not general intelligence
