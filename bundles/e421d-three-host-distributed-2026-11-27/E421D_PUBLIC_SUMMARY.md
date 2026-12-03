# E421-D — Three hosts, one governed memory, distributed verified evaluation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `THREE_HOST_DISTRIBUTED_VERIFIED_RSI_SUPPORTED`.**

Six deterministic research agents on three hosts shared one signed, hash-chained memory that was
replicated to both remote logs before every local commit. All three logs were **byte-identical**.
Every claim was admitted only after a **different host** re-executed it (51 remote verifications);
**3/3** signed false claims from the insider were refused.

The sealed batch was solved by **real OS processes on all three hosts** (machine-ids
`dc1d323a8bd14fd0bdbe3aeb992df5fa` and `3709fe90a7fd4d838fb8b3722f936e1f`)
and accepted only on a **2-of-3 agreement**. The shared governed library solved
**24/24** sealed tasks on salt 1 and
**24/24** on salt 2; the best single host solved
**5/24** and **5/24**; the primitives-only baseline solved
**5/24** and **3/24**. Injected into the reports: one flipped outcome and
one forged program; the quorum **detected the faulting host** and kept the honest count on both salts.

The admitted library grew **[36, 52, 64, 72]** across G0-G3, and the fixed development probe
rose **[0, 9, 11, 12]**. A closed transport to the third host refused the block with **0 local rows**.

- **79** signed entries; chain valid; all three logs identical.
- **51** claims verified by a different host's OS process.
- **3/3** poison claims refused, **0** admitted; memory never authorizes.
- **0 model calls**, $0 API.

## Limits

Three hosts in **one administrative domain** (the same operator's VPSs), not an independent party;
the remote processes really compute but the operator controls every host; the memory is a local
SQLite chain replicated to two remote JSONL logs with no distributed transaction or consensus; the
2-of-3 agreement protects against one faulty reporter, not two colluding hosts; constructed
microcosm; deterministic agents, not LLM agents; **not general RSI**; external reviewer
**NOT OBTAINED**.
