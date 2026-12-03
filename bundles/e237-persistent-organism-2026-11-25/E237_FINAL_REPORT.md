# E237 — Final report: the persistent governed organism

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: PERSISTENT_GOVERNED_ORGANISM_SUPPORTED.** The organism acquires two capabilities, is killed with SIGKILL in the middle of an episode, resumes from its durable store, and finishes with a journal identical to the uninterrupted run. An independent emergency key stops a third run with zero effects after the fence.

## What E237 asked (preregistered before any sealed task)
1. Does a durable organism survive forced process death mid-episode and resume with zero duplicate or lost effects?
2. Is the acquired capability identical after the restart?
3. Does an independent kill switch stop the campaign with zero effects after the fence?
4. Does every episode require a production-MCPGate ALLOW and a signed single-use permit?

## Results

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_forced_death_resume | **SUPPORTED** |  |
| H2_capability_preserved | **SUPPORTED** |  |
| H3_kill_switch | **SUPPORTED** | 3 |
| H4_governance | **SUPPORTED** |  |

- Reference campaign: **15 episodes**, journal head `418004033c0a6503…`.
- Interrupted campaign: killed at {'commits': 4, 'inflight': ['B:g0']}, **1 in-flight recovery**, **0 duplicate effects**, lost `[]`, extra `[]`.
- Sealed capability: A **25/48**, B carry-over **10/48**, B from primitives **13/48**. Identical in the reference and resumed runs.
- Kill switch: exit **3**, **0** commits after the fence, fence signature verified against the preregistered emergency key.
- Governance: **9/9** conformance tests behaved as specified.

## What this means
The measured claim is narrow and real: **a governed acquisition campaign can lose its process and continue from durable state without duplicating or losing a committed effect, while the independent kill switch remains authoritative.** That is the persistence and control layer the vision calls for, demonstrated end to end on a deterministic microcosm.

It is **not** a new intelligence result. The exploratory carry-over arm (B starting from the preserved A library) is reported but not a gating hypothesis; it does not establish cross-domain transfer, and the earlier transfer work (E232/E234/E235) already showed that gains are confined to shared concepts.

## Limits
- single host, one organism process at a time
- process death (SIGKILL), not host reboot or power loss
- deterministic constructed string domain; no model call
- in-process MCPGate boundary, not the hosted gateway
- B carry-over vs B_scratch is exploratory and not a gating hypothesis
- no new intelligence capability is claimed; this is a runtime persistence and governance test
- same team wrote the engine, tasks and verifier; no external reviewer
- engine source withheld from the public bundle; the verifier is record-level and re-applies published witnesses

## Resources
Wall clock **29.54 s**, **0 model calls**, **$0** API spend, one host, deterministic engines.

## Not established
Host reboot or power-loss recovery; concurrent organism processes; the hosted MCPGate boundary as the execution path; any new general capability; RSI; external review. The store is a durable journal, not a distributed consensus log.
