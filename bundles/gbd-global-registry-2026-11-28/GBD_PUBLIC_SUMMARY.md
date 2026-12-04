# GBD — the global run registry: one run, one vote, everywhere — while it is up

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `GLOBAL_RUN_REGISTRY_SUPPORTED`.** RCP showed that a run receipt bound only to the run is a
passport: the same run votes in every root. GBD makes the registry **global** and prices the
consistency.

| mode | capture (s1) | votes | availability | capture (s2) |
|---|---|---|---|---|
| NO_REGISTRY | 100% | 128 | 100% | 98% |
| GLOBAL | 0% | 4 | 100% | 0% |
| FAIL_OPEN | 100% | 128 | 100% | 98% |
| FAIL_CLOSED | 0% | 0 | 0% | 0% |
| PART_OPEN | 100% | 256 | 100% | 100% |
| PART_MERGE | 0% | 4 | 100% | 0% |


- **Global dedup closes re-homing:** per-root dedup gives **128** votes and captures **100%**; one global registry admits each run once, gives **4** votes and captures **0%**.
- **Availability is the price:** fail-open restores capture (**100%**); fail-closed admits **nothing** — the attacker cannot capture, and the honest colony cannot promote either (availability **0%**).
- **A partition that never merges is two worlds:** two partitions count **256** votes and capture **100%**; merging through the registry collapses them to **4** and **0%**.
- **The registry is real:** a SQLite `INSERT OR IGNORE` on the run id admits **4** distinct runs from **128** attempts, at **61.2 µs** per insert and **13.3 µs** per lookup on this host.

**0 model calls**, $0 API, two committed salts, six modes, 40 worlds each.

## The law

**One run, one vote, everywhere — while the registry is up and every boundary consults it.** A global
registry makes a run a single unit of evidence across roots. Its availability and consistency become
the new attack surface: fail-open restores re-homing, fail-closed stops the colony, and a partition
that never merges is two worlds.

## Limits

Constructed microcosm; the registry is a local SQLite table and the drill measures local latency, not
a distributed store; FAIL_OPEN and FAIL_CLOSED are modelled at the boundary; roots and receipts are
declared and pinned out of band; 40 worlds on one host; **not general RSI**; external reviewer
**NOT OBTAINED**.
