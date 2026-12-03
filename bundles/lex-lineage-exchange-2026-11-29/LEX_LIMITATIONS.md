# LEX-1 limitations

1. Constructed list-transformation tasks; the operator set, generator and cost model are
   operator-declared. The lineages choose, order and reuse candidates within it.
2. Two committed salts, three replicates each, one host. A replicate is a different task
   draw, not an independent organisation.
3. "Foreign" attribution is structural: a solve counts as foreign when the winning
   capability, or a parent of the winning schema, came from the other lineage. The search
   itself is not re-derived by the auditor (only every reported program is re-executed).
4. Lineage divergence is measured as skeleton Jaccard over each lineage's verified
   libraries at the end of phase 1.
5. The capability is verified against a constructed task's sealed rows, not the world.
6. No model was called and no weight changed; every number is a deterministic function of
   the salts.
7. The evaluator is this project's. No external reviewer has examined these results.
