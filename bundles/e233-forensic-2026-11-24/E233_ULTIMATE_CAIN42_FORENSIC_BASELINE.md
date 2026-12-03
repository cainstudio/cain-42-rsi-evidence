# E233 — Ultimate CAIN-42 forensic baseline

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Audit date:** 2026-11-24. **Latest scientific evolution:** E232 (`CONTENT_TRANSFER_SUPPORTED`, bounded). **Latest sealed evidence:** E232, OMEGA-000000162, verifier 563/563. **E233 is an integration audit, not a new capability result.**

## 1. What actually exists

| Area | Evidence | Status |
|---|---|---|
| OMEGA SEAL (issue/verify/redeem, numbered seals) | `platform-gateway/cain_omega_seal.py`, `/fabric/omega-seal*`, seal index | PRESENT |
| MCPGate enforcement boundary | `cain/mcp_proxy.py`, hosted decision path, tests | PRESENT for hosted actions; **not used by E231/E232 local compute** |
| 7-moat trust kernel | `platform-gateway/cain_trust_kernel.py`, tests, hosted routes | PRESENT |
| Signed evidence bundles + standalone verifiers | 13 published RSI bundles; 12/12 replication kit at audit | PRESENT |
| Canonical research status | `research-status.json`, Ed25519-signed, consumed by 3 sites + HF | PRESENT |
| Method transfer | E231 (59/90 vs 37/90, bounded) | PRESENT, constructed |
| Content transfer | E232 (13/40 vs 1/40 main; shared concepts only) | PRESENT, constructed |
| Persistent memory | AETHER-33, `cain/memory.py`, E69/E71 memory experiments | PRESENT as components; not one organism-wide memory |
| Research orchestration / workers | E68/E70/E72 fleets, queues, recovery | PRESENT as prototypes; not a production scheduler |
| World models / causal discovery | E109/E157/E163/E168 constructed studies | PARTIAL, constructed |
| Collective intelligence | E79/E110/E232-adjacent; no measured advantage at matched compute | PARTIAL / negative |
| Learning-mechanism RSI | E172 bounded positive; E232 mechanism selection **failed**; chain **plateaued** | PARTIAL / negative |
| Multi-generation RSI | E129/E135/E184 bounded; E185 audit; E232 0 promotions | PARTIAL, no external review |
| Graph / rule-based transfer domains | not built in E232 | ABSENT |
| External benchmark participation | no authorized access/credentials | BLOCKED |
| Independent external reviewer | none | BLOCKED |
| 12-system integrated organism | no single architecture binds all systems | ABSENT |

## 2. Reconciliation

- Repository history contains E231 and E232 on top of the E200/E201/E203/E205 line.
- E230 remains another session's claim; E220 is preregistration-only. E233 does not overwrite them.
- The public research status names **E232** as the latest published evolution and lists 12 completed studies. E233 is not presented as a new scientific result.
- E232's result is **content transfer on reused 2-op concepts**, not open-world knowledge acquisition. The same evolution records two negative results: automatic mechanism selection promoted a degenerate zero-macro variant (−13 target tasks), and the 5-generation chain produced 0 promotions.
- Historical claims that were corrected (E180, E183–E186, E188, E192) remain preserved in their bundles; this audit does not rewrite them.

## 3. Strongest verified capabilities

1. **Governed evidence**: signed bundles, Merkle roots, numbered OMEGA seals, standalone verifiers, tamper rejection, 12/12 clean-copy replication.
2. **Bounded transfer**: method transfer (E231) and content transfer on reused concepts (E232), each with fresh salts and matched controls.
3. **Task-level integrity**: E232 publishes the tasks and re-checks every recorded program against examples and held-out inputs (563 checks).

## 4. Strongest limitations

1. Constructed domains; no external benchmark or external reviewer.
2. No single integrated organism: memory, world models, workers, RSI and evidence are components, not one runtime.
3. No demonstrated improvement of the learning mechanism; E232's selection rule failed.
4. Transfer is confined to reused concepts; new concepts 0/20.
5. Research actions did not execute through MCPGate; only publication was OMEGA-sealed.
6. No sustained multi-day operation, no production integration, no third-party audit.

## 5. Non-negotiable status

**AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.** No result in this audit changes either status.
