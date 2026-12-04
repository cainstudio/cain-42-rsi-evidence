# E286 — Public summary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verification strength.** E283's 20-row audit accepted 27 wrong rules. Holding the learner fixed,
E286 varied only the audit: **20 rows → 12 false accepts; 40 → 3;
80 → 3; 120 → 0; 160 → 0**. A **40-row boundary-focused audit also reached 0**,
matching the long random audits at one third of the cost. The 160-row audit kept all
42/48 correct primary ONE_RANDOM rules and
42/48 on replication. All six run hypotheses passed.

An analysis-direction defect in the McNemar test was corrected with no raw row changed
(`E286_ANALYSIS_CORRECTION.json`). Constructed worlds; 0 model calls; external reviewer **NOT OBTAINED**.
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
