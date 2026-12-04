# EVG — the eviction gate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `BOUNDED_MEMORY_EVICTION_SUPPORTED`.** The organism has always assumed the shared memory can
grow. This study bounds it: four generations bring 12 useful macros each, the store holds 30, and a task
is solvable only if both of its macros survive. **Eviction is a retention policy**, and forgetting is
measurable.

| final solved of 32 | salt 1 | salt 2 |
|---|---|---|
| UNBOUNDED (64 slots) | 32 | 32 |
| **REGRESSION gate** | **21** | **21** |
| REGRESSION_STRICT | 22 | 21 |
| LFU | 19 | 20 |
| LRU | 17 | 16 |
| FREEZE at capacity | 16 | 16 |
| TRUST the insider's signature | 16 | 16 |
| RANDOM | 6 | 11 |

Per-generation retention (gen 1 / 2 / 3 / 4):

- **LRU:** 0/1/8/8 and
  0/0/8/8 — **recency forgets the past by design.**
- **REGRESSION:** 8/5/6/2 and
  7/8/5/1 — **history retained, frontier paid.**
- **FREEZE:** 8/8/0/0 — stops at capacity.

- **Bounded memory forgets:** LRU loses 15 and 16 tasks against an unbounded store.
- **The gate beats recency on accumulated capability:** **+4** and
  **+5** tasks.
- **Its cost is stated, not hidden:** generation-4 retention falls from **8** to
  **2** and from **8** to **1**.
- **Freezing stagnates** at 16 / 16, exactly the two generations admitted before the
  store filled.
- **A signature is not a behaviour:** trusting the insider's signed claims fills the store with false entries and ends at
  16 / 16; the verified arms reject **8** false claims per salt.

**0 model calls**, $0 API, two committed salts, eight policies, every governed memory verified.
**Not general RSI.** Constructed microcosm; deterministic arithmetic, not LLM agents; external reviewer **NOT OBTAINED**.

## The rule

**When the store is bounded, decide what the mission is allowed to forget.** Recency maximises the
frontier and loses the past; a regression gate maximises accumulated capability and pays for it on the
frontier. Neither is free. Freezing stops the organism at capacity, and trusting an unverified record
fills it with noise.

## Limits

- Constructed permutation microcosm on Z/64: a macro is a composition of two of eight base permutations; a task is a two-macro composition.
- Deterministic arithmetic, not LLM agents; the proposal stream, the 12 useful macros per generation and the 16 distractors are designed.
- The eviction policies are five fixed heuristics plus an unbounded and a freeze control; other policies are not tested.
- A task is solvable iff both of its macros' exact behaviours are in the store; partial credit is not modelled.
- Two salts on one host; the examiner is a program, not an independent reviewer.
- Not general RSI; external reviewer NOT OBTAINED; no third-party audit.
