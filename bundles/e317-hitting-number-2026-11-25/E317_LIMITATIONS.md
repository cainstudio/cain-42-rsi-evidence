# E317 — Limitations

- Constructed exact-length DNF worlds; two grammars; the E306 identification and certificate
  engines are pinned by SHA-256.
- The certificates come from the same learner and are **deliberately not disjoint**; E317
  measures that overlap rather than removing it.
- The denial price is combinatorial given the **published row sets**: it assumes the verifier
  audits one certificate uniformly and the attacker may place a lie at any row.
- The attacker knows the certificate row sets (they are the public certificates); it does not
  need to know which certificate will be audited.
- Forgery is priced per certificate and is not reduced by overlap in this design.
- 48 runs, up to 4 certificates each; k = 2 and 4; one host; 0 model calls; $0 API.
- The findings do not apply to disjoint certificates; that is the natural next experiment.
- External reviewer **NOT OBTAINED**; same team wrote worlds, certificates, attacker model and
  verifier; no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
