# IMB — the input-bound manifest: a forged denominator becomes a contradiction

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `INPUT_MANIFEST_SUPPORTED`.**

MAN closes the denominator but declares only `n`. IMB binds the manifest to the **inputs the evaluator
actually executed** (a separate identity's log), so a forged or truncated manifest is a **content
contradiction**, not merely an ordering anomaly.

| arm | false promotion (s1 / s2) | correct (s1 / s2) | estimate error |
|---|---|---|---|
| no manifest | **11.0% / 13.5%** | 89.0% / 86.5% | 0.193 / 0.188 |
| `n`-only manifest (MAN) | 3.0% / 3.5% | 97.0% / 96.5% | 0.078 / 0.079 |
| **input-bound manifest** | **3.0% / 3.5%** | **97.0% / 96.5%** | **0.078 / 0.079** |
| forged inputs, **no binding** | **62.5% / 54.0%** | 37.5% / 46.0% | 0.417 / 0.417 |
| forged inputs, **binding enforced** | **0.0% / 0.0%** | 0.0% / 0.0% | 0.000 / 0.000 |

- **The forgery works when nothing binds it:** **62.5% / 54.0%**.
- **Binding turns it into a contradiction:** the identical manifest is detected and **refused in every campaign**, so it declares **0%**.
- **Honesty costs nothing:** the bound arm matches the `n`-only arm exactly (97.0% / 96.5% correct, same error) and is never flagged or refused.

**0 model calls**, $0 API, two committed salts, six arms, 2,400 campaigns.

## The law

**A denominator is only as strong as the inputs it can be checked against.** `n` is a claim; the evaluator's
log is evidence. Bind the manifest to the log and a forged denominator stops being a plausible record and
becomes an arithmetic contradiction.

## Limits

Constructed microcosm; the evaluator is a study identity on the same host (a colluding evaluator is out of
scope); two forgery shapes; deterministic policies, **not LLM agents**; two salts on one host; **not general
RSI**; external reviewer **NOT OBTAINED**.
