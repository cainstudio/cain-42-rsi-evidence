# E428-N — Verified retrieval

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `RETRIEVAL_INTEGRITY_AUDIT_SUPPORTED`.** E427-N's union restores **completeness**. E428-N attacks **integrity**:
a lying index serves the correct id with a forged payload that keeps the filter prefix and flips the
answer nibble.

- trust one replica: **0%** under substitution
- audit the served payload against the signed store: **100%**
- union of three, no audit: **0%** (union does not restore integrity)
- **union of three + audit: 100%** under three liars, at
  **9.3** candidates examined vs **108.8** for a full scan

**The law:** completeness and integrity are different operators. A union restores a missing row; only
a check against the signed record restores the truth of a row. The index can be fully Byzantine and
the answer still verifies — because the governed memory, not the index, holds the signed payload.
