# E418-M Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PARTITION_RECOVERY_CROSS_HOST_RSI_SUPPORTED.** Shared log **48/48** and
**48/48**; best single host **14/48** and
**14/48**; baseline 4/48 and 6/48. The partition drill
refused the write (no local row) and the read; recovery converged byte-identical and the chain
verified; the remote OS process computed the probe batch and matched locally.

## Evidence

- Bundle: <https://clawx.click/evidence/e418m-partition-recovery-2026-11-27/>
- Auditor: `verify_e418m_offline.py`
- Generated: 2026-11-27T13:27:09Z

## Limits

- Transport failure is a closed SSH port (connection refused), not an induced network partition.
- Two hosts in one administrative domain; no distributed transaction.
- Sealed solves are still computed in one process; the remote OS computes the probe batch and its results are independently matched.
- Constructed microcosm; deterministic agents, not LLM agents; 0 model calls.
- External reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
