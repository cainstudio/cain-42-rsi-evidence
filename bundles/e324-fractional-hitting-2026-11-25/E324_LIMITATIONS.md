# E324 — Limitations

- Constructed exact-length DNF worlds; two grammars; E306 engines and the E317 certificate
  generator are pinned by SHA-256.
- The LP is solved on the stored certificate row sets; optimality is conditional on those sets
  and on the modelled one-lie denial.
- The audit distribution is over **certificates**, not rows; a real deployment must be able to
  randomise accordingly.
- The minimax assumes the attacker **knows** the audit distribution; a hidden or changing
  distribution is not tested.
- The fractional solution may be non-integral; integral audit schedules are not priced here.
- H1 failed: the optimal policy does not strictly beat uniform in every overlapping family.
  This is a genuine partial, not a relabelled success.
- 48 runs, k = 2/4; one host; 0 model calls; $0 API.
- External reviewer **NOT OBTAINED**; same team wrote worlds, certificates, LP and verifier;
  no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
