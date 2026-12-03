# E233 — Architecture of the intended organism (target, not current state)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

The intended architecture is one governed loop with shared identity, memory, evaluation and evidence:

```
OBSERVE → MODEL → PROPOSE → AUTHORIZE (OMEGA/MCPGate) → EXECUTE → VERIFY → REMEMBER → IMPROVE → PUBLISH
```

## Layers

1. **Identity and authority** — agent/workload identity, scoped grants, capability attenuation, revocation.
2. **Constitutional boundary** — MCPGate default-deny, single-use execution permits, resource-side enforcement, OMEGA-sealed decisions.
3. **General intelligence core** — reasoning/planning over multiple methods (not one model).
4. **World model** — explicit observed/inferred/hypothesized facts, prediction error, revision records.
5. **Persistent knowledge** — episodic, semantic, procedural and failure memory with provenance and invalidation.
6. **Transfer engine** — frozen source artifacts, no target leakage, depth/compute/memory-matched controls, negative-transfer detection.
7. **RSI engine** — explicit lineage, frozen predecessors, development-only promotion, sealed evaluation, rejected-candidate ledger.
8. **Collective intelligence** — specialist workers with a compute-matched single-agent control; consensus is not verification.
9. **Independent evaluation** — sealed tasks, hidden answers, adversarial tests, tamper fixtures, external reviewer when available.
10. **Evidence fabric** — immutable task data, signed manifests, standalone verifiers, public snapshots, one canonical status.
11. **Operations** — scheduler, checkpoints, recovery, resource accounting, emergency stop.
12. **Public surfaces** — cainstudio.online, mcpgate.online, clawx.click and HF consume one signed status and expose per-experiment evidence.

## Current gap

The repository contains components for each layer, but E233 found **no single runtime** that binds them. The highest-value integration work is not another benchmark: it is a **governed research runner** that routes each experiment's consequential actions through MCPGate, writes one lineage record, and updates one canonical status. That runner is the next engineering target.
