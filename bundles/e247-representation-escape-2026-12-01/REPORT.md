# E247 — escaping a representational ceiling by constructing new features

**Verdict: `REPRESENTATION_ESCAPE_SUPPORTED` · 8/8 hypotheses.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

The learner is a fixed conjunction architecture and cannot represent a 4-way parity at any budget. G1 diagnoses the positive structure with a Walsh transform and constructs the parity feature; G2 discovers that its own order-4 grammar is the bottleneck, expands to order 6 and reaches two families G1 misses; G3 drops the fixed bound and reaches order 7. A second lineage supplies a majority constructor and the verified exchange composes a capability neither lineage has.

- F4: G0 0.500 → G1 1.000
- F6: G1 0.500 → G2 1.000
- F7: G2 0.500 → G3 1.000
- Compute control: G0 with 8× restarts stays at 0.500.
- Collective: governed 1.000, isolated 0.875 / 0.750, random 0.875.

## Limits

- constructed boolean substrate; not an external benchmark and not a customer workload
- the learner architecture and the constructor grammar are declared by the designer; the organism discovers the missing representation, not a new algebra
- the escape is representational, not computational: G0_8X shows compute alone does not move it
- two salts on one host; the cross-lineage collective is two processes in one campaign, not independent organisations
- no external reviewer; the offline verifier re-executes the record from the salt
