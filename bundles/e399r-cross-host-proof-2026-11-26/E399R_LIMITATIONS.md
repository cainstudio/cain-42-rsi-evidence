# E399-R Limitations

- Two hosts in one administrative domain (local + 45.76.169.191); four real in-process PBFT engines.
- The log is appended over SSH; there is no distributed transaction across the two files.
- The proof shows membership in the committed root, not truth.
- The remote copy is fetched after the writes; a concurrent write would need a fresh root.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
