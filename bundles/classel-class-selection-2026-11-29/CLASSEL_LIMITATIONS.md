# CLASSEL limitations (do not override)

- **E1 failed for a design reason:** the selection named the *declared* truth class in only
  0.611/0.667 of environments, because the 3-bit truth table can represent the linear and
  parity targets exactly. Class identity is not the right target; accuracy is.
- **E4 failed and the "overfit" hypothesis is refuted:** with 120 labels there are ~15 rows per pattern,
  so the full table is not overfitting here. It generalises to 1.000.
- **SRM exceeds the class-given ORACLE** (1.0000 vs 0.9750): the oracle is
  constrained to the labelled family and the selector is not. That is a real result about oracle design,
  not evidence of intelligence.
- Constructed boolean functions on 6 features; 18 environments per salt; two salts on one host.
- Engine withheld; the auditor recomputes every arm mean from the exported rows.
- External review **NOT OBTAINED**. 0 model calls, $0. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**