# E343 — Limitations

- constructed exact-length DNF worlds (E306/E272 generator, two-literal terms, one negated literal) and the E306 learner/certificate engine, pinned by SHA-256
- the declared class is every distinct union of 1..K term masks over 8 features (K=2: 6,232 rules; K=3: 219,144 rules); it is enumerated exhaustively, not sampled
- certificates are greedy hitting sets (best of 5 restarts), verified sound over the enumerated class, but NOT proven minimum
- conditions T2_K2, T2_K3 and T3_K3 share worlds across the K=3 declaration where the truth grammar permits it; T2_K3 may refuse identification because the learner must rule out the extra term
- the one-edit decoy set is structural (single literal substitution); SAMPLE_ONE is fitted to that set only, which is the point of the arm
- RAND_MATCHED draws 20 random row sets of the class-greedy size; the reported leftover is the mean
- labels and rows are a design cost, not money or latency; one host; 0 model calls; $0 API; 0 weights trained
- engine source is withheld from the public bundle; the standalone verifier recomputes every hypothesis from the raw rows and the class sizes
- external reviewer NOT OBTAINED; the same team wrote the worlds, learner, classes and verifier; no third-party audit; not general intelligence
