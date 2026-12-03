# E439-R — Admission is not enough

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `POST_ADMISSION_AUDIT_AND_ROLLBACK_SUPPORTED`.** The poison arrives **after** the memory is already clean and trusted.
With no post-admission audit, **72** post-injection uses happen on a wrong
library and the final affected rate is **0%**. Auditing after every generation
detects it before any use (**0** exposed) and rollback restores
**100%**. Auditing every second generation exposes **24**
uses; auditing on the first failure exposes **1**.

| schedule | exposed uses | final affected | false usable |
|---|---|---|---|
| NONE | 72 | 0% | 2 |
| EVERY | 0 | 100% | 0 |
| EVERY2 | 24 | 100% | 0 |
| ON_FAILURE | 1 | 100% | 0 |

**The rule:** rollback restores capability; the audit schedule decides how many wrong actions
happen before it. An audit on first failure is cheap and nearly as good as a full audit every
generation on this microcosm.
