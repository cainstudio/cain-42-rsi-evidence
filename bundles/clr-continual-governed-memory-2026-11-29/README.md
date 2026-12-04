# CLR — one governed memory on a real stream

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict `CONTINUAL_GOVERNED_MEMORY_SUPPORTED`** after 75/75 independent checks.

Four agents, each seeing one quarter of 15 days of this host's real HTTP traffic, on one governed memory:
- **no loss against a pooled learner** — identical counts every day, both salts (H2);
- **retention beats recency**: 0.758253 / 0.769792 vs 0.533692 / 0.531824 for latest-day-only;
- **0 forged claims admitted**, 0 honest claims rejected;
- **pooling helps** (0.651403 / 0.661993 vs 0.552039 / 0.556546) — that is a data-quantity effect, not a smarter learner.

Real operational traffic, **not customer data**. One host. No external reviewer. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

Verify: `python3 -I verify_clr_offline.py .`
