# E437-R — Deleting a bad memory entry is not repair

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `LINEAGE_RETRACTION_AND_REBUILD_SUPPORTED`.** One admitted macro in a governed shared memory was wrong. Deleting
that one entry did **not** repair the memory: `7.0` descendants still pointed
at it and `0%` of the tasks that need its true behaviour stayed unsolved.
Retracting the whole lineage removed the corruption (`0` false usable entries) but still solved
`0%` of those tasks. Rebuilding from verified parts restored
`100%` — a **100-point** gain over lineage deletion.

| policy | affected tasks solved | false usable | records kept |
|---|---|---|---|
| NONE | 0% | 12.0 | yes |
| DELETE_ONLY | 0% | see report | yes |
| LINEAGE | 0% | 0.0 | no |
| REBUILD | **100%** | 0 | repaired |
| QUARANTINE | 0% | 0 | **12.0 false records** |

**The rule:** retract the lineage, then rebuild from verified parts. A tombstone or a single delete
keeps the corruption or breaks the descendants; only lineage retraction plus re-derivation restores
capability without keeping a false record.
