# E312 — Next plan

1. **Price under partial knowledge.** Give the auditor only k of the m contaminated rows and
   measure the forgery curve — an information-budget counterpart to the row budget.
2. **Certificate hardening.** Can the organism choose certificates whose contamination is
   large (harder to forge) without spending more labels? Measure the size/price trade-off.
3. **Denial-proof verification.** Since one lie denies a certificate, test re-auditing with a
   second independent panel on the same certificate: denial then needs two lies, and forgery
   still needs m per captured panel.
4. **Adaptive price.** Let the adversary spend its budget across identification and audit
   panels; compute the cheapest total corruption that forges the final answer.
5. **Human-auditor cost.** Replace the row budget with a priced human review and ask whether
   the certificate is economical for a real compliance workflow.
6. **Recruit the external reviewer.**
