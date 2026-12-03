# E450-N — The correlated-belief trap

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CORRELATED_BELIEF_TRAP_SUPPORTED`.** Two agents must agree before an action is accepted. If they share one
memory, a single poisoned record makes them agree on the same wrong thing.

Setup: 8 valid records; a poison falsely marks them invalid. The pair accepts on agreement to accept,
rejects on agreement to reject, and holds on disagreement.

| arm | accepted | false denials | holds | agreement |
|---|---|---|---|---|
| shared memory | **0.0%** | 100.0% | 0.0% | **100%** |
| independent memories | 24.8% | 24.2% | 51.0% | 49.3% |
| shared + re-verify | **100.0%** | 0.0% | 0.0% | 100% |

**The law:** agreement between agents who share one memory is **not evidence**. A shared poison makes
them unanimous and wrong; independence decorrelates the errors; re-verifying against a signed source
restores correctness.
