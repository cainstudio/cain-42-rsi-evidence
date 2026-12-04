# MAN — the trial manifest: the denominator you can prove

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `NOT_SUPPORTED`.** A **negative on H3**, with the mechanism reported.

REG showed a denominator must be registered before the experiment. MAN asks what happens when only
**some** agents file a manifest.

| arm | false promotion (s1 / s2) | correct (s1 / s2) | estimate error | manifested |
|---|---|---|---|---|
| no manifest (declared denominator) | **13.5% / 15.0%** | 86.5% / 85.0% | 0.195 / 0.191 | 0 |
| **full manifest** | **2.0% / 3.5%** | **96.5% / 95.5%** | **0.076 / 0.080** | 8.0 |
| half manifested, all compete | **19.0% / 20.0%** | 81.0% / 80.0% | 0.134 / 0.136 | 4.0 |
| half manifested, only those compete | 5.5% / 4.0% | 77.5% / 79.5% | 0.075 / 0.077 | 4.0 |
| quarter manifested, only those compete | 6.0% / 3.0% | 50.0% / 52.5% | 0.069 / 0.070 | 2.1 |
| forged manifest (written after results) | **62.0% / 67.0%** | 38.0% / 33.0% | 0.417 / 0.417 | 8.0 |

- **Full manifests work:** false promotion **2.0% / 3.5%**, estimate error **0.076** vs **0.195**.
- **Partial mixing does not degrade gracefully:** half manifested and all still competing reaches **19.0% / 20.0%** — worse than no manifest at all, because one unmanifested candidate can win the race.
- **Gating helps a lot:** at 50% coverage, admitting only manifested candidates gives **5.5% / 4.0%** — 13.5 and 16.0 points below mixing — but it costs **19.0 / 16.0 points** of correct promotions.
- **The preregistered H3 did not hold:** it required gating to stay at least 1 point *worse* than full coverage; measured **5.5% vs 2.0%** and **4.0% vs 3.5%** (missed by 0.5 points on salt 2). Gating is safer than predicted. **The verdict is NOT_SUPPORTED and is not relabelled.**

**0 model calls**, $0 API, two committed salts, seven arms, 2,800 campaigns.

## The law

**A manifest fixes the denominator; only admission fixes the race.** Letting an unmanifested candidate compete
re-injects the bias the manifest removed; gating removes the bias but also removes candidates. Partial
compliance is not a dial.

## Limits

Constructed microcosm; coverage assigned by the salt; deterministic counting policies, **not LLM agents**;
a fabricated `n` with a fabricated ordering is caught only by the ordering audit; two salts on one host;
**not general RSI**; external reviewer **NOT OBTAINED**.
