# GBD Limitations

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures the registry's effect on evidence, not the research procedures.
- The registry is a real SQLite table with INSERT OR IGNORE on the run id; the campaign's admission is exact over the admitted set, and the drill measures local insert/lookup latency.
- FAIL_OPEN and FAIL_CLOSED model an unavailable registry at the boundary; a real deployment must choose one and measure its availability separately.
- PART_OPEN models two partitions that never merge; PART_MERGE models a merge through the registry. A partition that never merges is two worlds.
- Roots, run ids and receipts are declared and pinned out of band.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- The registry is one local SQLite file. A distributed registry needs consensus on the run id, and
  its partition behaviour is the study's own limit, not a solved problem.
- Fail-closed is safe but not available: the honest colony stops with the attacker.
- The drill measures local insert/lookup latency on this host only.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
