# E384-M — Effect–Intent Reconciliation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: EFFECT_INTENT_RECONCILIATION_SUPPORTED**

The governed shared memory can check its own coherence: intent vs decision vs effect, from signed records
alone. Every one of six fault classes — unauthorized effect, silent failure, orphan effect, orphan decision,
parameter substitution, double effect — was detected **24/24**, with **0** false positives;
signatures verified on all 192 trajectories; memory-only resolutions refused 24/24. It detects, it never
repairs, and it grants no authority. 0 model calls.

Limits: constructed trajectories on one host; the record does not prove the effect occurred; no external reviewer.
