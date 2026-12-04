# E346 — Limitations

- constructed exact-length DNF worlds (E306/E272 generator, two-literal terms, one negated literal); the E306 world/grammar helpers are pinned by SHA-256
- the declared class is enumerated exhaustively (6,232 rules for K=2; 219,144 for K=3), not sampled
- the exact certificate is a cutting-plane integer program; optimality is proven when the solution covers every rule of the class (feasible and equal to the restricted optimum)
- the 75 s time box can leave an instance unproven; those instances are reported and still give a valid upper bound
- the LP relaxation gives a lower bound; a fractional LP optimum is expected and the integrality gap is measured, not assumed to be zero
- HiGHS through scipy.optimize.milp/linprog; solver behaviour can vary by host and version
- rows are a design cost, not money or latency; one host; 0 model calls; $0 API; 0 weights trained
- engine source is withheld from the public bundle; the standalone verifier recomputes every summary, hypothesis and the verdict from the raw rows (record-level, no solver re-execution)
- external reviewer NOT OBTAINED; the same team wrote the worlds, class, solver calls and verifier; no third-party audit; not general intelligence
