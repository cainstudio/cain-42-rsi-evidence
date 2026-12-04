# E350 — Limitations

- constructed exact-length DNF worlds (E306/E272 generator, two-literal terms, one negated literal); the E306 world/grammar helpers are pinned by SHA-256
- the declared class is enumerated exhaustively (6,232 rules for K=2; 219,144 for K=3), not sampled
- regions are the 16 feature-value half-spaces of the 8-bit row cube; a fault flips every row in one region (a single broken feature channel)
- a rule hidden by a region is one whose differing rows inside the certificate all lie in that region; the structural floor is the set of rules whose entire difference set already lies inside one region
- the minimum certificate is the best-of-5 greedy hitting set; the diversity repair is greedy (max hidden region first) and is not claimed minimum-cost
- exposure is a count of wrong rules a single-region fault can make consistent with the certificate; it is not a measured auditor acceptance rate
- rows are a design cost, not money or latency; one host; 0 model calls; $0 API; 0 weights trained
- engine source is withheld from the public bundle; the standalone verifier recomputes every summary, hypothesis and the verdict from the raw rows (record-level, no re-execution)
- external reviewer NOT OBTAINED; the same team wrote the worlds, regions, repair and verifier; no third-party audit; not general intelligence
