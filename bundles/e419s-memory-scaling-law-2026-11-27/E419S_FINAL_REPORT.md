# E419-S Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**GOVERNED_MEMORY_SCALING_LAW_SUPPORTED.** Shared memory **40/40** and
**38/40**; best private agent **9/40** and
**9/40**; same-experience single agent **40/40** and
**38/40**; gap **18** at N=4 and **31** at N=16. The governed
store refused every poisoned claim and the unverified store produced
**3** false capabilities.

## Hypotheses

- **H1_shared_beats_private16**: SUPPORTED
- **H2_gap_grows_with_team**: SUPPORTED
- **H3_memory_not_headcount**: SUPPORTED
- **H4_governance**: SUPPORTED
- **H5_unverified_harm**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e419s-memory-scaling-law-2026-11-27/>
- Auditor: `verify_e419s_offline.py`
- Generated: 2026-11-27T14:56:24Z

## Limits

- Constructed arithmetic microcosm (mod 1009, six primitives); not general intelligence.
- Agents are deterministic OS-process searchers with study-derived Ed25519 keys, not LLM agents.
- The private baseline is generous: its best agent is chosen using the sealed data.
- The single-agent control (SOLO) is given the same total experience, not the same wall-clock parallelism.
- Sealed solves are re-computed in the auditor from the revealed salts; there is no held-out model.
- Two salts on one host; external reviewer NOT OBTAINED; no third-party audit; not general RSI.
- 0 model calls, $0 API.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
