# RPL Limitations

- Constructed microcosm: 64 candidates over 256 Bernoulli rows, deterministic draws from the committed salt, not a field study.
- The recipe's hidden parameter is a tie-break that selects which 64 rows are evaluated; real software has many such parameters, and only one is modelled.
- Self-repetition is modelled as reusing the same private tie; a different implementation is out of scope.
- The completeness policy (50% of recipes omit the tie) is designed; the audit is a syntactic field check, not proof of full reproducibility.
- Two salts on one host; the auditor re-derives every candidate, recipe and decision from the revealed salt.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

- The audit is a syntactic completeness check plus exact reproduction; it does not prove that the record
  captures every hidden input, only that the one modelled parameter is present.
- Two agents are modelled: the author and the independent verifier. A colluding verifier is out of scope.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
