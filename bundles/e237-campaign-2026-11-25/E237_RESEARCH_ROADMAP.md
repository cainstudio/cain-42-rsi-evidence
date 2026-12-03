# E237 — Research roadmap

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

The roadmap is ordered by **information gain per authorized resource**, not by feature count. Each item names the bottleneck it attacks and the evidence it would produce.

## Tier 1 — complete the persistence story (highest value, cheapest)

1. **Host reboot and power-loss recovery.** E237 proves process death only. Run the same campaign on the development replica, reboot it mid-episode (boot-id change), resume, and show 0 duplicates and identical capability. **Gate:** boot-id change recorded; campaign COMPLETED; verifier PASS.
2. **Concurrent organism fleet.** N workers claim episodes from a leased queue; measure exactly-once under contention and throughput. E237 already shows 8 concurrent commits and 16 post-fence refusals; a fleet adds crash-while-holding-a-lease. **Gate:** 0 duplicate effects, 0 lost leases, 0 effects after kill.
3. **Permit revocation.** The lab reports it NOT_IMPLEMENTED. Add a signed revocation list checked at consume time, and a revocation drill in flight. **Gate:** revoked-but-unconsumed permit refused; no post-revocation effect.
4. **Cross-host durable state.** The store is local. Move to PostgreSQL with the same chain and fence semantics; repeat the interruption test across hosts. **Gate:** failover with monotonic fencing and 0 duplicates.

## Tier 2 — connect persistence to learning (the organism objective)

5. **Does durability make learning cheaper?** With the crash-safe store, repeat a multi-family acquisition campaign with and without preserved libraries at equal search. This is E236's retention question on a substrate that cannot lose work. **Gate:** preregistered, sealed, compute-matched.
6. **Archive vs greedy lineage under crash and restart.** E236 c8 is testing the static comparison; the open question is whether an archive survives interruption and still beats greedy. **Gate:** fresh salts, archive restored after kill, no duplicate effects.
7. **Knowledge consolidation with provenance.** E237's journal is a log, not a knowledge graph. Add typed items (concept, precondition, failure, contradiction), admission only after dev validation, and a revalidation queue. **Gate:** poison refused, contradiction preserved, no authority grant from memory.
8. **Retention under distribution shift.** Measure forgetting when the task distribution changes, not only when it repeats. The 2026 literature (DREAM Lab) says erosion is common; CAIN should try to reproduce that negative result before claiming a fix.

## Tier 3 — the RSI bottleneck (highest scientific value, hardest)

9. **Make the selection signal predict cross-family performance.** E163/E164 showed within-family validation predicts sealed performance (ρ 0.669) but cross-family validation does not (ρ 0.224). This is the central bottleneck. Candidate attacks: multi-family meta-dev, leave-one-family-out, worst-family selection, and a held-out *interface* rather than a held-out task. **Gate:** preregistered, fresh families, compute-matched, negative published if negative.
10. **Test whether an improved process improves its own next improvement.** E172 showed a bounded +0.0672 gain from a self-selected process. The next test is second-order: does the improved process select a better successor than the original process does, on a fresh family, at equal budget? E168's Q1 failed. **Gate:** sealed, replicated, external review still absent.
11. **A deeper matched control.** Always include a depth-4 / 2× compute / random archive control; E201 showed the depth-4 search can win. **Gate:** the claim is only made against the strongest control.

## Tier 4 — integration and evidence

12. **One typed state and one evidence spine for the twelve systems.** E233 found co-location, not integration. Define a message schema, a shared identity, and a conformance suite that proves data flows between research, memory, verification, governance and evidence. **Gate:** an end-to-end mission that fails if any interface is stubbed.
13. **Hosted execution path.** Every episode through `cainstudio.online/mcp` with a scoped key, including a refusal and a revocation drill. E235/E237 only used it as a read-only preflight. **Gate:** hosted ALLOW, hosted DENY, hosted KILL.
14. **External benchmark access.** ARC-AGI-3 / SWE-bench / GAIA require authorized credentials and budget. Until then these are **BLOCKED**, not passed.
15. **External reviewer.** Publish a reviewer kit (preregistration, raw rows, verifier, reproduction commands) and recruit one independent reviewer. Nothing in E237 substitutes for this.

## Explicit non-goals for the next evolution

- No new moat, no rename, no second CAIN.
- No claim that AGI exists or that RSI is more than experimental.
- No production deployment of a cognitive candidate.
- No claim of 24/7 operation without measured uptime.
- No paid API spend without owner approval.

## Success criterion for E238

A single evolution that closes **one** Tier-1 item with sealed evidence and **one** Tier-3 question with a preregistered result (positive or negative), published on all four surfaces with an OMEGA seal. Breadth without a closed loop is the known failure mode.
