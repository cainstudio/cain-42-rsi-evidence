# CEV — the colluding evaluator: binding needs a quorum

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `EVALUATOR_QUORUM_REQUIRED`.** IMB binds a manifest to the evaluator's log. CEV makes the evaluator
an adversary: an honest evaluator returns the executed inputs, a colluding one returns the forged manifest, and the
colony takes a majority of three real OS processes.

| arm | false promotion (s1 / s2) | detected | correct | evaluators |
|---|---|---|---|---|
| honest1 | 0.0% / 0.0% | 100% / 100% | 0.0% / 0.0% | 1 |
| collude1 | 57.5% / 68.5% | 0% / 0% | 42.5% / 31.5% | 1 |
| quorum2of3 | 0.0% / 0.0% | 100% / 100% | 0.0% / 0.0% | 3 |
| collude2 | 57.5% / 68.5% | 0% / 0% | 42.5% / 31.5% | 3 |
| control | 1.5% / 3.0% | 0% / 0% | 98.0% / 95.0% | 1 |
| oracle | 0.0% / 0.0% | 0% / 0% | 100.0% / 100.0% | 0 |

- **One colluder defeats binding:** the forgery declares on **57.5% / 68.5%** and nothing is detected.
- **Two-of-three with one colluder detects and refuses every campaign** (false promotion **0.0%**).
- **Two of three colluding defeats the quorum** (**57.5% / 68.5%**) — the limit.
- **An honest agent is never flagged** (1.5% / 3.0% false promotion).

**0 model calls**, $0 API, two committed salts, six arms, 2,400 campaigns, three distinct evaluator processes per quorum arm.

## The law

**Binding is only as independent as the evaluator.** One colluder is outvoted; two are not. A log is evidence only
when a majority of independent evaluators agree on it.

## Limits

Evaluators are real OS processes on **one host**; process separation is shown, host independence is not. Only
log-level collusion is modelled. External reviewer **NOT OBTAINED**.
