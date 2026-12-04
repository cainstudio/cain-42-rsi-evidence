# E392-M — Two-Host Governed Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `TWO_HOST_ENCRYPTED_MEMORY_SUPPORTED`.**

The memory log itself is appended to **two hosts** on every write; the head is notarized in the PBFT
quorum; the export is fetched from the **independent replica** and audited there; values are encrypted
at rest and a deleted record's **key is destroyed** (true key-erasure).

| measure | value |
|---|---|
| replicated writes | **10** entries + 1 tombstone = **11** lines on both hosts, **identical** |
| quorum seal | sequence **1**, **NOTARIZED**, head == receipt digest |
| independent-replica audit | **10/10 checks passed** |
| divergence | **detected**, replica **restored** |
| at rest | ciphertext only; export has **no plaintext and no key** |
| erasure | deleted record **KEY_DESTROYED**; marker absent on both hosts; tombstone targets the prior hash |
| model calls | **0** |
