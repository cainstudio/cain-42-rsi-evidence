# CLW limitations (do not override)

- **Constructed environments.** The world is a controlled partially observable system: the state is
  3840-bit observations under a hidden regime whose transitions
  are sparse GF(2) maps. It is not a physical world, not a customer workload, and not an external benchmark.
- **Designed candidate space.** The research procedures search eight pre-registered probe/switch
  configurations. "Research" here is a designed policy space, not open-ended architecture search, and
  the improvement mechanism is a selection rule, not a program writer.
- **The engine is withheld.** The public auditor checks the record (hashes, signatures, chain, the
  selection logic and every hypothesis) but does not re-execute training. The engine hashes are frozen
  in `CLW_ENGINE_FREEZE.json`.
- **Two salts on one host.** They are independent worlds, not independent operators.
- **Governed execution is in-process on loopback** through the production JIT issuer. It is not the
  deployed cluster and not a third-party gate.
- **The registry is a SQLite file on one host.** It survives process restart (checked); it is not a
  distributed store, and a host failure would lose it.
- **Level 2, not level 3.** H3 shows the improved research mechanism selects a better capability at an
  equal budget. H9 (generation 2) is exploratory and does not gate. No claim of compounding
  self-improvement across many generations is made.
- **External review NOT OBTAINED.** Same team wrote the capability, the research procedures, the store
  and the auditor.
- 0 model calls, $0 API. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**