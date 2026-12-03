# REG — the denominator registry: a memory of successes is a memory of nothing

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict (A1): `DENOMINATOR_REGISTRY_SUPPORTED`** — with the first sealed run, **v1**, published beside it as
**`NOT_SUPPORTED`** (see below).

Agents always report a success and only sometimes report a failure. A colony that counts only the reported
trials estimates the effect from a biased denominator: the null rate rises from 0.50 to about 0.71.

| arm | false promotion (s1 / s2) | correct (s1 / s2) | mean estimate error |
|---|---|---|---|
| count reported trials | **14.5% / 9.0%** | 85.5% / 91.0% | 0.191 / 0.191 |
| registry written **after** the results | 14.5% / 9.0% | 85.5% / 91.0% | 0.191 / 0.191 |
| **registry written before any result** | **3.0% / 4.5%** | **97.0% / 95.5%** | **0.076 / 0.078** |
| registry + 20% audit of missing trials | 3.0% / 4.5% | 97.0% / 95.5% | 0.076 / 0.078 |
| oracle | 0.0% / 0.0% | 100% / 100% | 0.000 / 0.000 |

- **Registration more than halves both errors:** false promotion falls from **14.5% / 9.0%** to **3.0% / 4.5%**, and the mean estimate error from **0.191** to **0.076**.
- **A registry written after the results changes nothing** (14.5% / 9.0%) and is flagged by the ordering audit in **every** campaign; the honest registry has **0** violations.
- **The audit arm changes nothing**, because a registered-but-missing trial is already counted as a failure. The fix is the denominator, not more reading.
- **v1 is published, not hidden:** with the original "registered ≤ 4%" gate it measured 4.0% / 5.5% and returned **NOT_SUPPORTED**. The residual is ordinary selection error among eight candidates, which a registry cannot remove.

**0 model calls**, $0 API, two committed salts, five arms, 2,000 campaigns.

## The law

**A memory of successes is a memory of nothing.** A signature proves a result happened, not how many trials
were run. Register the denominator before the experiment, or the colony will divide by the number of
results that survived.

## Limits

Constructed microcosm; one bias (60% of failures omitted); deterministic counting policies, **not LLM
agents**; invented successes and duplicated trials are not modelled; two salts on one host; **not general
RSI**; external reviewer **NOT OBTAINED**.
