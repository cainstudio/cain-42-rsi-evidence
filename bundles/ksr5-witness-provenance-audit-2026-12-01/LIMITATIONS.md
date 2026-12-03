# KSR-5 audit — limitations
- Record-level audit of a feedback channel; no LLM repair was re-run (0 model calls, $0) because the combined API ledger is already past the $8 working budget.
- "Detection" is measured on buggy modules only; false-positive rate of the witnesses on correct fixes is not measured (no reference fixes exist for the new families).
- The six NEW families were authored by an operator (an abandoned session), not generated independently; they are generator-disjoint from the witness library, not from the human authors. Builders were brace-escaped (D1).
- Literal overlap is a syntactic proxy for leakage; semantic leakage without shared literals is not counted (so 0.75 is a lower bound for the KNOWN families).
- 3 salts, 48 KNOWN and 18 NEW tasks; one host; same team; no external reviewer; self-generated key (integrity, not identity).
- This study does not test second-order RSI, cross-domain transfer of a capability, or memory. It tests whether one claimed RSI mechanism is autonomous and general. It is neither.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
