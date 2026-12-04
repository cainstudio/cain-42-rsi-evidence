# E418-M — Transport failure and recovery for the cross-host governed memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `PARTITION_RECOVERY_CROSS_HOST_RSI_SUPPORTED`.**

With the SSH transport closed, a write was **refused and added no local row**, and a remote read was
**refused**. After recovery the append succeeded and both host logs were **byte-identical** with a
valid chain. A real remote OS process (machine-id `dc1d323a8bd14fd0bdbe3aeb992df5fa`) computed the probe
batch and its results matched the local check. The powered sealed set (48 tasks per salt) was solved
**48/48** and **48/48**
by the shared log, versus **14/48** and **14/48** for the best
single host; the primitives-only baseline solved 4/48 and 6/48.

- **59** signed entries; partition write refused; no local row; read refused.
- **3/3** poison claims refused, **0** admitted; the library was unchanged.
- **0 model calls**, $0 API.

## Limits

Transport failure is a closed SSH port (connection refused), not an induced network partition; two
hosts in one administrative domain; sealed solves are still computed in one process (the remote OS
computes the probe batch); constructed microcosm; deterministic agents, not LLM agents; **not general
RSI**; external reviewer **NOT OBTAINED**.
