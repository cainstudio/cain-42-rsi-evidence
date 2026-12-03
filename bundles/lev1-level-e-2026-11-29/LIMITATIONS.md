# LEV-1 limitations

- constructed permutation world with a planted motif hierarchy (finite, though not saturated within 6 generations)
- process space is operator-declared: 3 extraction x 3 curriculum x 2 admission = 18 configs
- no model calls, no weights; library is monotone so retention is trivial and not tested
- single host; same team wrote world, engine and analysis; no external reviewer
- The preregistration file was written and hashed at 22:36:17Z, before the first lineage started (22:36:38Z); its git commit (29131f5f8) landed a few minutes later because of a stale lock left by another session.
- Engine source is withheld (IP rule); this verifier recomputes every statistic from the exported rows but does not re-execute the search.
- 12 lineages: H1 missed the Holm-corrected threshold (p=0.055, needed 0.01). The study is underpowered for effects of ~0.01-0.02 AUC.
- No external reviewer; study key is self-generated (integrity, not identity).
