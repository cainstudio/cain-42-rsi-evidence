# E444-N — The audit's independence curve

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `AUDIT_INDEPENDENCE_CURVE_SUPPORTED`.** E423-N counted auditors; E442-N randomised which records are audited.
E444-N asks what the count is worth when the auditors are correlated.

| arm | rho=0 | rho=1 |
|---|---|---|
| single auditor | 79% | 81% |
| two agree (both must be right) | 63% | — |
| majority of three | **88%** | **82%** |

- **Independence is the asset:** a 3-panel recovers 88% when its auditors are
  independent, and collapses to a single auditor (82%) when their verdicts are
  copies.
- **More auditors can be worse:** requiring two agreeing auditors at rho=0 reaches only
  63%, **below one auditor** (79%), because a single miss
  is repeated.
- The decay is monotone in rho.

**The law:** count unique evidence, not opinions. A panel's value is its independence; unanimity
amplifies a miss.
