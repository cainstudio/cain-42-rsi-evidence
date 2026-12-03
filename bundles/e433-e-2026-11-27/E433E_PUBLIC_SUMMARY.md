# E433-E — Erasure vs proof

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `ERASURE_PROOF_BOUNDARY_SUPPORTED`.**

Keep **24/24**. A tombstone keeps the chain and the content, and hides the field from use (**17/13**). A **tail hard delete is invisible to the chain** (proof **True**) while the content is gone; a middle delete (**False**) and a payload mutation (**False**) are detected. **Commit-then-delete** keeps a verifiable certificate of the erased set (proof **True**) but cannot keep the content.

**The finding: an append-only chain detects mutation and middle deletion, not truncation.** Erase only what you committed to first; a pinned head/root is required to prove erasure.

## Limits
Constructed value-algebra microcosm; deterministic arithmetic, not LLM agents; erasure is a SQL delete or payload mutation, not a disk wipe; 0 model calls; external reviewer NOT OBTAINED; not general RSI.
