# EBQ — the experiment queue is a governed commons

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `EXPERIMENT_QUEUE_GOVERNANCE_SUPPORTED`.** Six agents share one processor: 240 experiments, 200 units of capacity.
Each agent declares the value of its own work; A0 declares 10 on every item.

| arm | value s1 | s2 | A0 share (s1) | cost-4 processed (s1) | worst agent units (s1) |
|---|---|---|---|---|---|
| VERIFIED (upper bound) | 699 | 693 | 0.185 | 0.383333 | 25 |
| SHORTEST | 680 | 672 | 0.242424 | **0.0** | 30 |
| DECLARED (greedy on claims) | 596 | 583 | **0.5** | 0.333333 | 16 |
| FIFO | 460 | 451 | 0.17 | 0.3 | 33 |
| **DRR** | 460 | 451 | 0.17 | 0.3 | 33 |
| **WFQ** | 460 | 451 | 0.17 | 0.3 | 33 |

- **Declared value is captured:** A0 takes **0.5 / 0.5** of the units and the colony
  delivers **596 / 583** true value against a verified-value ceiling of **699 / 693**.
- **Shortest-first starves expensive work:** **0.0 / 0.0** of cost-4 experiments
  are processed, against **0.3 / 0.3** for fair queueing.
- **Fair queueing bounds starvation and capture:** the worst agent gets **33** units (fair share 33.333333),
  and the liar is held to **0.17**.
- **Fairness costs value:** FIFO delivers **65.8% / 65.1%** of the verified ceiling.
- **Governance:** every dequeue records declared and true value; the false declarations are found; chain and
  signatures verify; a tampered declaration is detected; **no authority from memory**.

**0 model calls**, $0 API, two committed salts.

## The law

**A queue that trusts declared value is captured by whoever lies loudest.** A fair queue bounds both
starvation and capture, but it buys that with delivered value. The governed memory must record what was
claimed and what was true, so the gap is auditable.
