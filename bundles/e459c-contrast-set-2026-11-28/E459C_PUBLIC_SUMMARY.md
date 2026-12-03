# E459-C — The Contrast Set

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `CONTRAST_SET_EXPLANATION_SUPPORTED`.** All seven gates held.

The E458-P campaign promoted a winner from **48 signed records**. E459-C asks the harder question:
**what is the minimal evidence for "why this winner over that runner-up"?**

- **Contrast set: 8.0 of 48 records (16.7%)** on both salts.
- **Sufficient and minimal: 24/24 and 24/24** (salt 1), **24/24 and 24/24** (salt 2): it preserves the pairwise comparison and every single removal breaks it.
- **A random subset of the same size reproduces the comparison 0.0% / 0.0%** of the time.
- **The contrast spans ≥2 agents in 24/24 and 24/24** worlds.
- **Pairwise explanation costs more than the winner's cause set:** 24/24 and 24/24 worlds, **8.0 vs 4.0** records — the winner's 4-record cause set versus the **8 records** needed to explain the margin.
- **A false record is rejected:** the insider's three 100-score records win **24/24**, appear in the contrast set, and are rejected **24/24**, restoring the winner.
- **2448** signed memory entries; chain and signatures verified; cross-tenant, replay, authority and tamper probes refuse. **0 model calls**, $0 API.

## Limits

Constructed scored-record microcosm; deterministic arithmetic, not LLM agents; the contrast set is
greedy-minimal, not proven minimum; the quorum is four, so both sides need four records; the insider
is a declared weak adversary; one host; two salts; external reviewer **NOT OBTAINED**.
