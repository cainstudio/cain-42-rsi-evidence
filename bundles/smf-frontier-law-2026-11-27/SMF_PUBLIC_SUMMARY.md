# SMF — the governed-memory frontier law

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `GOVERNED_MEMORY_FRONTIER_AND_AGENT_SUBSTITUTABILITY_SUPPORTED`.**

Four agents share one signed, hash-chained memory across two hosts. Generation 0 learns the 36
two-primitive macros; each later generation pairs parts that already live in the memory, so the
reachable composition length doubles — **2 → 4 → 8 → 16 → 32 → 64 primitives** — over five
generations. On two committed salts the shared memory solved **72/72** and **72/72** held-out
recombination tasks; the best isolated agent solved **1/72** and **0/72**; a primitives-only
agent solved **1/72** and **0/72**.

The mechanism ledger separates what carries the advantage:

- **Depth.** A loop stopped after generation 1 (4-primitive reach) solved **26/72** and
  **24/72**; it is exactly zero on the two deepest bands (16 and 32 primitives).
- **Admission.** Blindly trusting a signed claim whose ops do not produce the claimed behavior —
  a poisoned hub adopted in place of the real one — solved **30/72** and **30/72**: the lie
  propagates through every later lineage. Exact recomputation refused all three poison claims.
- **Persistence.** After revoking an agent at generation 3, replacing it, and completing the
  frontier, the shared memory solved **14/14** and
  **18/18** of the sealed tasks that depend on the departed
  agent's parts. The same memory with that agent's entries deleted solved
  **8** and **9**. The parts outlive the agent.
- **Headcount.** A single agent with the same total solve budget reached **72/72**: parity. In
  this microcosm the lever is the governed memory, not the number of agents — reported, not hidden.

**244** signed entries; chain and signatures valid; both host logs byte
identical; a closed SSH port refused the write and the read with no local row; recovery converged;
the successor agent wrote 12 compounds; **3/3** poison claims refused, **0**
admitted; **0 model calls**, $0 API.

## Limits

Constructed microcosm; the frontier doubles by construction of the schedule; sealed tasks are
held-out recombinations of learned parts, not arbitrary deep programs; only the FULL arm uses the
real two-host memory; the transport drill is a closed port, not an induced partition; deterministic
agents, not LLM agents; **not general RSI**; external reviewer **NOT OBTAINED**.
