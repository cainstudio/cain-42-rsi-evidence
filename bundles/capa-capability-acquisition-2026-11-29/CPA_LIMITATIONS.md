# CPA limitations

- Constructed random CNF families; verdicts are objectively checkable but this is not an external SAT benchmark.
- The rule grammar is human-designed; the organism selects and verifies a rule, it does not invent a new inference rule.
- The 'unseen' family (4-SAT) is a near transfer (still random CNF at a different width and density); far/structural transfer is not attempted.
- The incumbent is one fixed weak rule; a stronger incumbent would shrink the measured gap.
- UNSAT is established by exhaustive DPLL completion, not by a third-party DRAT proof object.
- The independent re-execution is a second OS process on the same host, not an independent organisation.
- Two salts x 24 instances; the examiner is a program; 0 model calls; external reviewer NOT OBTAINED; not general RSI.

## Disclosures

- The rule grammar is human-designed. The organism selects, verifies and admits a rule; it does not
  invent a new inference rule.
- The unseen family is a near transfer (4-SAT at a different width and density). Far transfer,
  structural transfer and a different incumbent are not tested.
- UNSAT is established by exhaustive DPLL completion, not by an independent DRAT proof object.
- The independent re-execution is a second OS process on the same host, not an independent
  organisation. External reviewer **NOT OBTAINED**.
- 0 model calls; no neural weights; two salts, 24 sealed instances each.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
