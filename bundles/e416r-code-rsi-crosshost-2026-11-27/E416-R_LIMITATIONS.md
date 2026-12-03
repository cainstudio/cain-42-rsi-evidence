# E416-R Limitations & Honest Scope

- **Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL. Bounded experimental Python code-synthesis RSI test; **not** general intelligence, LLM code generation, or unrestricted RSI.
- **Constructed search space:** 4-stage Python data-transformation pipelines synthesized from parameterized candidate templates; 0 model calls, $0 API, 0 weight updates.
- **Administrative domain:** Both hosts (local + `45.76.169.191`) are in the same administrative domain; PBFT notarization uses four real in-process PBFT engines (`quorum_qaas`).
- **Evaluator assumption:** Independent verification uses a held-out validation suite and stage oracle; production deployments require customer-owned test suites.
- **Audit & key scope:** Self-generated Ed25519 bundle key (integrity, not external CA identity); engine source withheld from public bundle (all 6,400 sealed Python re-executions and remote epoch proofs independently verified offline); external independent reviewer **NOT_OBTAINED**.
