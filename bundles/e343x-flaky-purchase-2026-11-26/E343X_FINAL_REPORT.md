# E343-X — Final report: Per-Read Flaky Purchase Source

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E342-R modelled a flaky purchase source as a per-attempt
capture state. A real flaky source returns individual labels, each of which can be independently wrong.
E343-X asks whether the E334 certificate builder ever turns that into forged evidence, or fails closed,
and what re-reading each label buys back.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds) | **24** |
| certificates built across every config | **710** |
| certificates a truthful audit rejects | **0** |
| certificates that name a wrong rule | **0** |
| clean control complete / clean | **100%** / **100%** |
| single-read complete at 1% / 5% / 10% | **41.7%** / **4.2%** / **0.0%** |
| three-read complete at 1% / 5% / 10% | **100.0%** / **62.5%** / **16.7%** |
| five-read complete at 1% / 5% / 10% | **100.0%** / **83.3%** / **45.8%** |
| five reads over three at 10%: completion / reads | **+29.2%** / **2.15x** |
| three reads vs five at 1%: reads | **60.0%** of five |
| three reads vs five at 5%: reads | **57.8%** of five |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_flaky_reads_never_forge_evidence | **SUPPORTED** |
| H2_single_read_collapses_under_flakiness | **SUPPORTED** |
| H3_rereading_restores_availability | **NOT_SUPPORTED** |
| H4_five_reads_extend_the_high_noise_frontier | **SUPPORTED** |
| H5_three_reads_are_efficient_to_five_percent | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Flaky reads are a refusal channel, not a forgery channel.** Across **710**
   certificates, **0** failed a truthful audit and
   **0** named a wrong rule. A corrupted read that is load-bearing makes a
   different rule unique, so the builder stops with `other_rule` instead of certifying it. A corrupted
   read that is not load-bearing is dropped by the certificate minimiser. The certificate is
   self-protecting.
2. **A single read collapses under flakiness.** The clean control completed **100%**
   of cells; one read per label completed **41.7%** at 1%, **4.2%** at 5%
   and **0.0%** at 10%. At 10%, every single-read cell stopped with `other_rule`.
3. **Re-reading buys most of the availability back, but not all of it.** Three reads completed
   **62.5%** at 5% and five reads **83.3%**; at 10% five reads reached
   **45.8%** (replication salt **58.3%**). H3 required **55%** on the
   pooled run; the pooled five-read rate was **45.8%**, so **H3 is NOT_SUPPORTED** and the
   preregistered verdict is **NOT_SUPPORTED**. The gate is at the boundary: the replication salt alone
   cleared it, the pooled run did not.
4. **Five reads are the high-noise lever, at a price.** At 10% five reads added
   **+29.2%** completion over three for **2.15x**
   the reads (H4 SUPPORTED).
5. **Three reads are the efficient point up to 5%.** Three reads kept **80%**
   of five reads' completion at **57.8%** of their reads at 5% (H5 SUPPORTED).
6. **Replication** repeated H1-H5 on the second salt (replication cells **12**,
   replication unsound certificates **0**).

## The frontier

- **0% flakiness** -> one read is enough.
- **1% flakiness** -> one read already fails almost half the time; three reads restore full completion
  for about three times the reads.
- **5% flakiness** -> three reads reach **62.5%**, five reach **83.3%**.
- **10% flakiness** -> three reads reach **16.7%**, five reach **45.8%**; neither
  restores full availability, and the preregistered 55% pooled gate was missed by five reads.

## What this does not show

Constructed exact-length DNF worlds; the E306 learner/certificate engines are pinned by SHA-256. The
anchor is honest and verified in every cell. Per-read corruption is independent and memoryless with a
fixed rate; a coherent decoy adversary is E342-R/E341-M, not this study, and a correlated read channel is
not tested. The truthful audit is a construct: the truth is known, so it is a reference endpoint, not a
deployment oracle. Label reads are a design cost, not money or latency. One host, 0 model calls, external
reviewer NOT OBTAINED, engine source withheld; the standalone verifier recomputes every summary from the
raw cells.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 cells with ten
configs each, the row chain, the manifest, the deviations and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
