# E408-R Limitations & Honest Scope

- **Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL. This study is a bounded experimental RSI test on executable guard-policy ASTs, **not** general intelligence or unrestricted RSI.
- **Constructed domain:** 48 deterministic worlds over an 8-attribute action schema on one host with 4 specialist OS processes + 1 Byzantine process.
- **Zero model calls:** deterministic bounded clause search (220 evals/agent/gen); no LLM weights were modified.
- **Evaluator assumption:** independent validation uses a held-out validation split and a label oracle for counterexample verification; production deployments require customer-owned ground-truth test oracles.
- **Single-host store:** SQLite WAL `synchronous=FULL` on one host; distributed multi-host replication is evidenced separately in E392-M/E399-R/E402-R.
- **Single-generalist note:** `SINGLE_GENERALIST` saturates its deterministic beam width (~1,242 unique candidate evaluations/world vs ~3,448 across 4 specialists), so it is reported transparently as an informative reference rather than a preregistered hypothesis.
- **Deviation D1 (preserved):** In v1, `multiprocessing.Pool(4).map()` scheduled two specialist tasks sequentially onto one OS pool worker in 1 of 24 primary worlds (`min_distinct_pids_per_world=3`), tripping H5's `>=4` distinct PIDs/world check despite 16/16 crypto/firewall probes and H1–H4 passing. Fixed in v2 by assigning each of the 5 agents its own dedicated persistent OS process (`_AgentFleet`); v1 report and freeze are preserved verbatim in the signed bundle; no domain, threshold, salt, or hypothesis changed.
- **Key & audit scope:** self-generated Ed25519 bundle signing key (integrity, not external CA identity); engine source withheld from public bundle (full AST re-execution and record-level verification published); external independent reviewer **NOT_OBTAINED**.
