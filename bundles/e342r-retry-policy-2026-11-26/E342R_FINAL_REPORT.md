# E342-R — Final report: Retry Policy for a Flaky Purchase Source

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: RETRY_POLICY_FRONTIER_MAPPED.** E341-M showed a captured purchase fails closed and that one
retry from an honest source recovers. E342-R asks how to retry when the source is flaky: retry blind,
or probe the source first?

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds) | **24** |
| persistent capture: success in any arm | **0%** |
| persistent: blind labels / four-probe / eight-probe | **48.6** / **36.8** / **34.4** |
| persistent saving: four probes / eight probes | **24.3%** / **29.2%** |
| probe detection of a captured attempt: four / eight | **48.6%** / **76.4%** |
| intermittent: success single / blind-3 / health-8 | **45.8%** / **83.3%** / **83.3%** |
| mostly honest: blind / four-probe labels | **67.2** / **70.2** (**+4.3%**) |
| wrong families in any policy | **0** |
| maximum attempts observed | **3** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_persistent_fails_and_probes_help | **SUPPORTED** |
| H2_retry_raises_availability | **SUPPORTED** |
| H3a_probe_saves_when_capture_persists | **SUPPORTED** |
| H3b_probe_costs_when_capture_is_rare | **SUPPORTED** |
| H4_no_wrong_family | **SUPPORTED** |
| H5_attempts_bounded | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Persistent capture cannot be retried into success.** Every policy succeeded in
   **0%** of cells. Retrying blind only spends more labels on attempts
   that cannot succeed.
2. **A probe pays when capture persists.** Four probes detect **48.6%** of
   captured attempts and eight detect **76.4%**; four probes cut the label
   spend by **24.3%** and eight by **29.2%**.
3. **Retrying raises availability when capture is intermittent.** Three blind attempts lift success
   from **45.8%** to **83.3%**, and health-gating
   keeps **83.3%** — it does not trade away availability.
4. **A probe is overhead when capture is rare.** Under mostly-honest capture, four probes cost
   **+4.3%** and eight cost **+12.9%**, because they almost
   always pass and only add labels.
5. **No policy ever retains a wrong family.** The builder's uniqueness guard is the backstop in every
   arm: **0** wrong families.
6. **Attempts stay bounded** at 3 in every run.
7. **Replication** repeats all four effects on the second salt (persistent saving
   **27.1%**, intermittent
   **25% → 67%**,
   mostly-honest overhead **+6.2%**).

## The policy frontier

- **Persistent capture** → probe first (four rows is enough to save a quarter of the labels).
- **Intermittent capture** → retry; a probe neither helps nor hurts availability much and costs labels.
- **Rare capture** → retry blind; a probe is pure overhead.
- In every case, the builder's guard keeps the wrong-family count at zero.

## What this does not show

Constructed exact-length DNF worlds; the E306 learner/certificate and E334 builder engines are pinned
by SHA-256. Capture is independent per attempt with a fixed probability; a persistent adversary is the
100% end. Probe rows are sampled deterministically and may overlap the anchor trace. Label counts are
a design cost, not money or latency; the retry cap is three by design. One host, 0 model calls,
external reviewer NOT OBTAINED, engine source withheld; the verifier recomputes every hypothesis from
the raw cells.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 cells with
three regimes and four policies, the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
