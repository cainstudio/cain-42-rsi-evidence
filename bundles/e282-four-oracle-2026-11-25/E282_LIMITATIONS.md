# E282 limitations

- Constructed exact-length DNF worlds; not an external benchmark.
- Same team wrote the worlds, oracle panels, learner and verifier.
- The colluding pair lies on one hash-selected 20% row set; disjoint collusion uses two fixed hash buckets; neither is
  an optimal adversary.
- The external anchor E is honest by construction. A real deployment needs a verifier outside the panel; without one,
  a 2-2 tie cannot be resolved (only abstained on).
- The FULL arm's anchor-per-label figure counts its 40-row anchor audit; the MINIMAL figure counts only its disputed
  audit rows, so the cost comparison is stated per learning label and disclosed here.
- Abstention is safe but not live: CONSENSUS4 learned 24/24 correct rules yet verified 18/24 because its audit
  abstained. Safety and liveness are different endpoints.
- Replication of H1 fell one world short (19/24 vs 20); the verdict is PARTIAL, not SUPPORTED.
- 0 model calls, 0 API spend, 0 weights trained; no neural component.
- External reviewer NOT OBTAINED; no third-party audit; self-generated evidence key (integrity, not identity).
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
