# SMF Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**GOVERNED_MEMORY_FRONTIER_AND_AGENT_SUBSTITUTABILITY_SUPPORTED.** Salt 1: FULL **72/72**, generalist **72/72**, isolated **1/72**,
depth-limited **26/72**, no-admission **30/72**, memory-loss **43/72**, primitives
**1/72**. Salt 2: FULL **72/72**, isolated **0/72**, depth-limited **24/72**,
no-admission **30/72**, memory-loss **45/72**, primitives **0/72**.

Frontier (composition length in primitives by generation): {"0": 2, "1": 4, "2": 8, "3": 16, "4": 32, "5": 64}.
Development solves per generation: {"1": 16, "2": 16, "3": 16, "4": 16, "5": 16}.

Churn: cetus revoked at generation 3, eris joined with a new key and no private state, generations
4-5 completed (12 eris compounds). Sealed tasks depending on cetus-owned parts:
salt 1 **14**, solved by FULL **14**, by memory-loss
**8**; salt 2 **18**, FULL **18**,
memory-loss **9**.

## Evidence

- Bundle: <https://clawx.click/evidence/smf-frontier-law-2026-11-27/>
- Auditor: `verify_smf_offline.py` (recomputes every entry hash/signature, every admission, every
  sealed program by execution, all counts, the churn contrast and the verdict)
- Generated: 2026-11-27T15:04:24Z

## Limits

- A constructed microcosm: 1009 values, six unary primitives, six examples per task; composition length doubles by construction of the schedule.
- Agents are deterministic in-process research agents with study-derived Ed25519 keys; they are not LLM agents.
- Sealed tasks are held-out recombinations of parts the organism learned; they are not arbitrary programs outside its composition family.
- Only the FULL arm uses the real two-host memory; the other arms are in-process replays of the same schedule (disclosed).
- The transport drill closes the SSH port (connection refused) and is not an induced network partition.
- Sealed solves are computed in one process; the remote OS computes only the probe batch.
- 0 model calls, $0 API; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
