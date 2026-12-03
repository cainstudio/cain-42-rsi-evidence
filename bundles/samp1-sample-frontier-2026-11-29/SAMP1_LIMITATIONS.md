# SAMP-1 limitations (do not override)

- Constructed boolean targets on 6 features; three generator families; 2% label noise.
- Selection uses 40 hold-out labels at **every** budget, so the hold-out is larger than the fit set at n=20;
  that asymmetry is part of the design and is the reason the selector can reject the table early.
- TT3 is a full 8-entry table over the best 3-bit triple; the "class" is therefore extremely expressive.
- SRM again exceeds the class-given ORACLE at low budgets (0.9872 vs 0.9328)
  because the oracle is constrained to the labelled family.
- Engine withheld; the auditor recomputes every per-budget arm mean from the exported rows.
- Two salts on one host. External review **NOT OBTAINED**. 0 model calls, $0. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**