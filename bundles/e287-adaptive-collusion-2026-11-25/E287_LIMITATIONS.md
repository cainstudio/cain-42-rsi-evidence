# E287 limitations

- Constructed exact-length DNF worlds; not an external benchmark.
- Same team wrote the worlds, collusion strategies, anchors, learner and verifier.
- AUDIT_TARGET and ALL_ROWS tie every row of the relevant phase; a subtler adversary is not tested.
- The single bad anchor lies on a fixed 20% set; a fully inverted anchor would only add abstention and is not tested.
- The three-anchor quorum assumes at most one bad anchor and shared provenance; real anchors may not be independent.
- **The 40-row audit is too weak:** one wrong rule passed it (6 protocol / 8 true-audit accepts). The verdict is
  NOT_SUPPORTED because H5 required zero. This is a limitation of verification strength, not of the panel.
- Abstention is safe but costs liveness: an audit that ties too often withholds valid claims.
- 0 model calls, 0 API spend, 0 weights trained; no neural component.
- External reviewer NOT OBTAINED; no third-party audit; self-generated evidence key (integrity, not identity).
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
