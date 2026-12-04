# E310 — Limitations

- Constructed exact-length DNF worlds; two grammars (8/3/3 and 9/4/3); no external benchmark.
- The identification and certificate engines are the published E306 engines, pinned by SHA-256.
- Audit panels are modelled by flip masks. `shared` repeats the identifier's lie set exactly:
  it is the worst case, not an optimal adversary. `targeted` is adaptive to the certificate rows,
  not to the verifier's internals. No auditor learns across rows.
- The 2-of-3 audit quorum assumes at most one of its three panels is compromised per row.
  A correlated majority of audit panels is not covered and would forge.
- The audit is a per-row label judgement; agreement is not truth outside the modelled assumptions.
- One honest run failed closed at the 100-label budget (inherited from E306). It is a liveness
  limit of the identification front end, not an auditor effect.
- 48 runs, 47 certificates, 384 arm decisions; one host; 0 model calls; $0 API.
- An independent two-liar auditor forged 0 but refused 47/47: a lying
  auditor can destroy liveness without producing a false accept.
- External reviewer **NOT OBTAINED**; same team wrote worlds, auditors, learner and verifier;
  no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
