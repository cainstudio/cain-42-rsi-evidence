# E361-R — next plan

1. **Widen the hypothesis class.** An out-of-class drift cannot be repaired inside the declared class;
   the next step is to add a small exception layer (one- and two-row overrides) and re-run the same
   certificate-gated acceptance against the wider class.
2. **Adversarial sampling.** Replace the uniform sample with a sample chosen to separate the surviving
   candidates (E296 hypothesis-space pinning), and measure the label saving against the candidate cap.
3. **Noisy labels.** Repeat the post-detection gate with a flaky source and the E340–E349 re-read/split
   policies; the certificate audit's row count is the budget.
4. **Live boundary.** Put the drift alarm, the quarantine decision and the certificate audit behind the
   production MCPGate interceptor with single-use permits (E343-G/E345-R).
5. **Regional drift.** Combine with E350's regional analysis: a regional change is not a one-row change
   and needs its own detected-row set.
