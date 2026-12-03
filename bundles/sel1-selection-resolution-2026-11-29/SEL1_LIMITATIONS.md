# SEL-1 limitations (do not override)

- **Constructed boolean-function microcosm.** The library is fixed by construction to
  {STUMP, TREE2, X2}; this study isolates selection, it does not discover the library.
- **Unequal label cost is the intervention.** FIRST40 uses 40 selection labels; ALL160, MARGIN and
  PAIRED use 160. The comparison is "more validation vs cheaper selection", and the cost is reported.
- **FIXED_TREE2 is the two-mechanism control** that OEC-2 lacked: growth must not be worse than it.
- **ORACLE uses the 200 clean test labels** and is an evaluator-only upper bound on selection.
- **Engine withheld**; the auditor re-derives every hypothesis from the exported rows.
- Two salts, 36 environments each, one host. External review **NOT OBTAINED**.
- 0 model calls, $0 API. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**