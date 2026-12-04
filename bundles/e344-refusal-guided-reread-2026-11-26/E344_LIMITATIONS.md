# E344 — Limitations

- constructed exact-length DNF worlds (E272 generator) and the E306 learner/certificate engines, pinned by SHA-256
- the anchor is honest and verified in every cell; this study isolates the repair policy
- per-read corruption is independent and memoryless at a fixed rate; a coherent decoy adversary and a correlated channel are not tested
- repair reads only fresh rows; anchor rows are truthful and are never re-read
- the counterexample is the symmetric difference between the implied rule and the claim; when it contains no fresh row the policy falls back to the most recent fresh row
- at most 10 repairs per certificate; two extra reads per repair; majority over an odd number of votes
- the truthful audit is a construct with the truth known, not a deployment oracle
- reads are a design cost, not money or latency; one host; 0 model calls; $0 API; 0 weights trained
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
