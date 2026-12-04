# E354 — Next plan

1. Add a row-covering pre-filter for out-of-class change (e.g., hashCode-style probes over the cube).
2. Price a two-level check: certificate for in-class drift + a rotating row sweep for out-of-class change.
3. Test minimal drifts that flip a *block* of rows (localized, not single-row).
4. Measure the same blind spot when the drift model is adversarial and knows the certificate.
5. Commission an external reviewer; H7 remains BLOCKED until one exists.
