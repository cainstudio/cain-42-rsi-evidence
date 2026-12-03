# MOD-1 limitations

* Constructed boolean families over 8 input bits; not an external benchmark.
* The primary metric is **mean best agreement**, a near-miss measure. The exact-solve count is reported and
  did **not** increase, so this is not a claim that the system solves more tasks outright.
* The model was given the **names** of the failing families (not the tasks, not the answers). The blind
  ablation shows the gain depends on that diagnosis.
* The random arm draws expressions of the same size from the same expression grammar, which controls for
  depth; it does not control for every way a model's output could differ.
* Six diagnosed salts and two blind salts on one host. No external reviewer, no independent reproduction.
* The model's output was compiled by a strict AST allowlist; a rejected expression is reported, not repaired.
* Spend is estimated from returned token counts at published list prices; it is not provider billing.
