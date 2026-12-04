# E312 — Limitations

- Constructed exact-length DNF worlds; two grammars; the E306 identification and certificate
  engines are pinned by SHA-256.
- The **strategic auditor is worst-case**: it knows the identifier's lie set D and the
  certificate rows. A real adversary may not; the random arm is the lower-information
  comparison.
- Budgets are **oracle lie rows**, not money, latency or a general cost model.
- The 2-of-3 quorum assumes **two of three** audit panels can be captured and coordinated.
  That is the failure case, not a deployment claim; E310/E311 measured the correlated failure.
- Denial is measured by flipping one certificate row; it produces a **refusal**, never a
  false accept.
- The contamination m depends on the certificate; the measured mean is 3.71 rows over
  24 captured certificates, not a guarantee for every future certificate.
- 9216 decisions; one host; 0 model calls; $0 API.
- External reviewer **NOT OBTAINED**; same team wrote worlds, auditors, learner and verifier;
  no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
