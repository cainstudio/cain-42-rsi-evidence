# E333 — Limitations

- Constructed exact-length DNF worlds; two grammars; the E306 identification/certificate
  engines and the E317 certificate generator are pinned by SHA-256.
- Captured families only; k = 4 certificates from one learner.
- Cost is the certificate's **row count**. Row-audit latency, money, rate limits and
  correlated row costs are not priced.
- The budget is an **expectation**: a randomised schedule is assumed implementable and the
  realised cost may vary around it.
- The attacker is a single lie row; multi-row and adaptive attackers are not priced.
- The FREE arm is the unconstrained E324 schedule, computed here with the cost-constrained
  solver at B = max cost.
- Thresholds were calibrated on E324's **published** rows (disclosed); E333's salts and
  worlds are fresh.
- Preregistered verdict **NOT_SUPPORTED**: **H1 failed** (cost is not a binding constraint
  in this geometry, 16.7% < 25%). H2–H6 hold. The failure is kept, not relabelled.
- 12 primary and 12 replication families; 48 rows; one host;
  0 model calls; $0 API.
- External reviewer **NOT OBTAINED**; same team wrote worlds, certificates, LP and verifier;
  no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
