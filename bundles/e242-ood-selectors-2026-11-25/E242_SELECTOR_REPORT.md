# E242 — Selector report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- 32 selectors requested, **24 committed**, 24 passed the development screen.
- Every selector passed the AST allowlist (no imports, no while, no dunder names, limited attributes/builtins) and the isolated subprocess with a 2 s timeout.
- The selector receives `dev_solved` (uid → primitive sequence), the primitive names, a macro cap and a seed; it returns macro sequences of 2–8 primitives.
- The reference selector sorts development solutions by length and takes the first distinct ones. The model's selectors implement variants of that idea; the sealed result is the test.
- Code is withheld from the public bundle; each SHA-256 is in `E242_SELECTOR_COMMITMENTS.json`.
