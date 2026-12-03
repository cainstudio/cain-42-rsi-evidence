# IOP-1 limitations

1. **Constructed microcosm.** Six designed boolean families over 8 features. Nothing here is an external
   benchmark, a customer workload, or a claim about general intelligence.
2. **Operator-authored mechanism library.** LINEAR, TREE2, PARITY3, TT3 and the PARITY_K candidates were
   written by the operator. The organism selected among them and **constructed WALSH_PARITY** from a
   measured spectral diagnosis; it did not invent a new inductive bias outside that diagnosis.
3. **The research-process comparison is fair but narrow.** The blind process enumerates a fixed library in
   a fixed order; the oracle-order arm is reported so the cost of not knowing the order is visible. Other
   orderings and other diagnoses are untested.
4. **One improved process, no meta-generation.** H (third-order RSI) is **NOT TESTED**. There is no
   evidence of compounding across successive generations of research processes.
5. **Record-level verification.** `verify_iop_offline.py` regenerates every world from the revealed salts
   and recomputes every sealed accuracy from the exported predictions and every hypothesis from the
   reported numbers. It does **not** re-fit the models, so a fabricated prediction string that exactly
   equals the regenerated labels would not be distinguished from a real one by this verifier alone.
6. **Self-generated keys.** The registry and bundle signatures establish integrity and authorship, not
   third-party identity. No external reviewer has examined IOP-1.
7. **Single host.** All ten processes ran on one machine. "Restart" means a new OS process reading a signed
   file, not a reboot or a multi-host deployment.
8. **The mux/DNF boundary.** DNF2 (OR of two conjunctions) is outside every inherited hypothesis class;
   the composed router scores 0.82 against 0.86 for a cold scan. That loss is published, not hidden.
9. **Label noise.** Training and development rows carry 1% label noise; sealed test rows are clean. A
   different noise model would change the spectral diagnostic and the thresholds.
10. **Amendment A1.** The amended run was designed after campaign A exposed a brittle absolute cut-off.
    Campaign A is preserved as NOT_SUPPORTED; the amendment is published with its reason and its hash
    committed in the freeze.
