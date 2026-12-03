# E356 — Limitations

- constructed exact-DNF worlds; the truth is a 3-term x 3-literal rule over 8 features
- oracles are deterministic lie masks over rows, not language models; one_random lies on ~20% of rows
- the single arm reads only the liar; the colony takes the 2-of-3 majority; both use the same E281 learner
- cost matching: single budget 300 rows vs colony 100 rows x 3 reads per row
- the independent audit (40 fresh rows) is a reference endpoint with the truth known, not a deployment oracle
- the scope is narrow: collective correctness under Byzantine error, not general research superiority (E155/E79/E157 negative)
- one host; 0 model calls; $0 API; 0 weights trained
- engine source is withheld from the public bundle; the standalone verifier recomputes the hypothesis table and the name rule from the raw episodes
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
