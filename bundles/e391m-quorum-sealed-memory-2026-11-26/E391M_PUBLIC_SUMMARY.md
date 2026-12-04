# E391-M — Quorum-Sealed Shared Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `QUORUM_SEALED_MEMORY_PROOFS_SUPPORTED`.**

The shared memory's tenant chain head is notarized in the PBFT quorum; a standalone auditor replays
the exported chain from a clean copy; reads require a signed grant; retention hides expired records;
and a deletion leaves an append-only tombstone proving which prior entry it supersedes.

| measure | value |
|---|---|
| records | **20** (4 agents x 5) + 1 tombstone |
| quorum seals | pre-deletion **1**, final **2**, both **NOTARIZED** |
| auditor (clean copy) | **8/8** export checks; tampered export **rejected** |
| read grants | no grant **GRANT_REQUIRED**; wrong tenant **GRANT_MISMATCH**; valid grant reads |
| retention | **18** visible, **2** hidden, chain keeps **20** |
| deletion | tombstone targets the prior hash; **21** chain entries, **18** visible |
| model calls | **0** |
