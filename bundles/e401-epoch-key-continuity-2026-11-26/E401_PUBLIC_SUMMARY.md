# E401 — Epoch key rotation and continuity

**Verdict: EPOCH_KEY_CONTINUITY_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E400-R chains epoch roots under one study key. E401 rotates the key every 4 epochs and asks how a reader
proves the next epoch belongs to the same log.

| policy | transitions | full chain | breaks | old-key epoch rejected | 1-sig transition rejected | stripped transition rejected |
|---|---|---|---|---|---|---|
| NO_ROTATION | 0 | yes | 0 | 0% | 0% | 0% |
| NO_LINK | 2 | no | 2 | 0% | 0% | 0% |
| LINKED | 2 | yes | 0 | 0% | 100% | 100% |
| LINKED_REVOKE | 2 | yes | 0 | 100% | 100% | 100% |

**The law.** Rotation without a transition signed by **both** the old and the new key breaks continuity at
the boundary. A linked transition restores it; **revoking the old key** is what stops it from signing new
epochs. Rotation without revocation proves continuity but leaves the old key able to forge. Development-only
selection chose **LINKED_REVOKE** (2 transitions, full chain, old key rejected).

24 sealed stores · 8 development stores · 0 model calls · $0 API · 0 weights. Engine source withheld; the
standalone verifier recomputes every cell and the verdict.
