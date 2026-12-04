# E361-R — Detection is not recovery

**Verdict: CERTIFICATE_GATED_RECOVERY_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E358 detects drift. E361-R asks what the organism may do **after** the alarm. On 72 episodes
(24 instances × in-class / one-row / two-row drift):

- **KEEP_OLD** is correct after an in-class drift in **0/24** episodes.
- **FORCE** (nearest consistent rule, no audit) falsely accepts out-of-class drift in **28/48**
  episodes; **FAIL_CLOSED** (16-row random audit) in **27/48**.
- **TARGETED_CERT** (detected rows + 64 fresh labels, accept only after auditing the candidate's
  **class certificate**) has **0/48** false accepts and recovers
  **24/24** in-class drifts.
- **QUARANTINE** has 0 false accepts and 0 recoveries: safe, not live.

Mean labels: FORCE **64.0**, FAIL_CLOSED **75.3**,
TARGETED_CERT **66.8**; certificate audit at most **10** rows.
Replication: **SUPPORTED**. 0 model calls · $0 API.

**Rule:** after a drift alarm, do not force a rule from fresh labels and a random audit; gate
acceptance on the candidate's **class certificate** (plus the detected rows), or quarantine.
