# CIC-3 limitations (do not override)

- Constructed boolean families over nine features; four fixed mechanisms; two fresh salts on one host.
- **What is inherited is the composite's *structure*** (a parity part, a residual tree part, and the two
  feature halves), not its fitted parameters. The third generation re-learns only the binding. Refitting a
  composite's second part against a target that also contains a third component corrupts it; that is why the
  design changed before sealing (D2).
- F4 is the same generator as F3 with the halves swapped — an unseen *family*, not an external benchmark.
- The gate3 stable-candidate rule (D1) is a new module; CIC-2's gate2.py is untouched.
- Persistence is a fresh interpreter over one SQLite file on the same host, not a reboot.
- Engine withheld; the auditor recomputes every mean, hypothesis and the registry chain from exported rows.
- External review **NOT OBTAINED**. 0 model calls, $0. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**