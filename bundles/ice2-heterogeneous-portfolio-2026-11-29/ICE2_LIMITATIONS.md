# ICE-2 limitations (do not override)

- **One task class.** All four families are random 3-SAT at SAT/UNSAT regimes. They are different
  hardness and satisfiability regimes, **not four different domains**. Cross-domain transfer is not claimed.
- **Heterogeneous portfolio, declared.** The portfolio is three DPLL configurations plus three WalkSAT
  noise settings. The organism selects and routes; it does not invent a solver.
- **The budget is per capability, not a common currency.** DPLL gets 300k literal visits; WalkSAT gets
  5k flips / 2 s. They are roughly comparable in cost but are not the same unit.
- **The "ORACLE" is dev-selected, not a sealed upper bound.** It is the best capability on the 8 dev
  instances; on sealed it can be beaten (LEARNED 43 vs 37, 39 vs 34). It bounds routing *information*,
  not sealed performance.
- **The router probes 4 dev instances per family**, so it pays a small information cost; fixed arms do not.
  The comparison is therefore conservative for the router on cost and still favours it on solved count.
- **The auditor re-executes every sealed row** with the study's deterministic solver and recomputes
  references on a 2-per-family sample. It does **not** independently re-implement DPLL/WalkSAT.
- Two salts on one host; same team; 0 model calls; $0 API. External review **NOT OBTAINED**.
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**