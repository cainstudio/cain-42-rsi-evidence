# E311 — Limitations

- Constructed exact-length DNF worlds; two grammars; the E306 identification and certificate
  engines are pinned by SHA-256.
- The auditor's lie set is a **uniform random subset** of a reference set. A strategic adversary
  that chooses the subset to cover the certificate is E310's targeted case (effectively 100% on
  the certificate) and is not sampled here.
- Overlap is a fraction of the reference lie set, not a correlation coefficient.
- The 2-of-3 audit quorum assumes at most one fully compromised panel. The (1,1,0) cell is the
  correlated majority and is reported as a failure; (1,0.5,0.5) and (0.5,0.5,0.5) show that
  partial correlation between two panels can also outvote one.
- 50 draws per certificate per cell; small per-cell counts at low overlap (0% and 1% rates are
  exact endpoints or near-zero empirical rates).
- One honest run failed closed at the 100-label budget (inherited from E306); it is a liveness
  limit of the identification front end, not of the auditor.
- 26400 decisions; one host; 0 model calls; $0 API.
- External reviewer **NOT OBTAINED**; same team wrote worlds, auditors, learner and verifier;
  no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
