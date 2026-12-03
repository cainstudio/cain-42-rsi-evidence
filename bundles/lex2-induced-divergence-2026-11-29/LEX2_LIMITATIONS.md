# LEX-2 limitations

1. Constructed list-transformation tasks; the operator set, generator and cost model are
   operator-declared.
2. Two committed salts, three replicates each, one host.
3. "Foreign" attribution is structural: a solve counts as foreign when the winning
   capability, or a parent of the winning schema, came from the other lineage.
4. Disjointness is by skeleton class (10 classes each, drawn from a 343-class pool); the
   lineages still share the same op alphabet and task generator.
5. Phase 2 mixes 6 + 6 + 8 tasks; the class-crossing counts are per lineage per class set.
6. No model was called and no weight changed. No external reviewer has examined this.
