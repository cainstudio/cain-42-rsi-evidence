# E306 — Limitations

- Constructed exact-length DNF worlds; two grammars (8/3/3 and 9/4/3); no external benchmark.
- Decoys are coherent alternative rules (one- and two-literal), not optimal adversaries.
- The independent auditor is **truthful by construction**. The result is a conditional
  soundness theorem ("if the certificate rows are truthful"), not a deployment claim.
- The certificate is greedy-minimal, not guaranteed subset-minimal: uniqueness is not monotone
  in the label set, so a smaller subset can sometimes identify the same rule. A cap keeps rows
  and is reported; the measured sizes are upper bounds on the true minimum.
- Uniqueness is capped (4,000 masks / 2,000,000 nodes) and fails closed; a capped search never
  counts as an accept.
- One honest run (grammar B, primary salt) stopped at the 100-label budget before claiming.
  This is a liveness limit of the front end, not a certificate failure.
- 120 runs, 108 certificates, 600 arm decisions; one host; 0 model calls; $0 API.
- Rule-level corruption is broad; the cost-matched random audit was also sound. E306 does not
  claim certificate auditing beats random auditing in detection, only in completeness and cost
  against full-trace auditing.
- External reviewer **NOT OBTAINED**; same team wrote worlds, adversary, learner, certificate and
  verifier; no third-party audit; self-generated evidence key (integrity, not identity).
- **Namespace:** the E306 identifier was briefly held by a concurrent verification-budgeted
  anchoring study, which moved to **E307** before this study froze E306; the handoff is recorded
  as deviation **D0** and no sealed result, salt or hypothesis was affected.
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
