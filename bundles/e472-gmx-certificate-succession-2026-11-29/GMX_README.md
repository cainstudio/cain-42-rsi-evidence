# GMX — certificate succession with anti-retraction

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

A successor certificate to GMA. The **12 predecessor members are carried unchanged** (after verifying
the predecessor's signature); **6 new members** are verified from clean copies by their own auditors.
The rule is monotone:

1. the predecessor certificate verifies;
2. every predecessor member appears with the same Merkle root, seal number and verdict;
3. no `NOT_SUPPORTED` verdict may be upgraded or deleted;
4. every new member's own auditor exits 0 with its seal ALLOWED and its root matching.

| | |
|---|---|
| members | 18 (12 carried + 6 added) |
| record-valid | 18 |
| supported / negative | 15 / 3 |
| auditor checks | 987 / 987 (unknown for 8) |
| scope root | `bbb29f45d07ef1d98a2453a8df5867b8059586328996627d3178159a7cace99b` |
| predecessor | e470-gma-assurance-certificate-2026-11-29 · `edb6cd98b8f2a1e85e1ab33ae72a49349d7e1500ead81df9b75c519e4117f90d` |

**What it adds:** a certificate that grows cannot quietly lose a member or turn a negative into a
positive. **What it does not add:** truth, independence, or a re-run of the carried studies.
