# E423-N — Who audits the failure?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `NEGATIVE_KNOWLEDGE_AUDITOR_QUORUM_SUPPORTED`.** A signed counterexample is only as trustworthy as its auditor.
With one insider claiming a false failure against the truth:

- **trust any witness** (single): the truth is lost in **0%** of poison worlds.
- **one auditor**: still lost in **0%** when that auditor colludes.
- **two unanimous auditors**: truth kept in **100%** of one-colluder worlds,
  but lost in **0%** with two colluders.
- **three unanimous auditors**: truth kept in **100%** with two colluders.
- **majority of three**: ties unanimous-2 (one colluder tolerated), fails at two
  (0%).

Clean-world capability is preserved by every audited arm
(single 100%, one_auditor 100%, unanimous2 100%, majority3 100%, unanimous3 100%).
The audit overhead is **1.43%** of the isolated row reads.

**The law:** a false counterexample is admitted when the number of colluding auditors reaches the
audit threshold. Unanimous-k tolerates k−1 colluders; a majority of k tolerates ⌈k/2⌉−1.
Auditing a witness costs one row per auditor, not a re-run.
