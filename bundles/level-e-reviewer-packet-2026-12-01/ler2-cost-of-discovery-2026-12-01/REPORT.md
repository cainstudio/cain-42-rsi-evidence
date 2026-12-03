# LER-2 — the cost of discovering the repair

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Verdict:** `DISCOVERY_NOT_IDENTIFIABLE` · hypotheses 4/6 · 0 model calls · external review NOT OBTAINED.

## Question
LER-1 showed the supplied materiality repair replicates and that two discovery procedures lose to it. How many meta-evaluations identify the repair from the organism's own confirmed outcomes, and does any meta-budget pay for itself?

## Measured (12 lineages per salt, 2 salts, six sealed generations per arm)

| arm | cumulative true | total evaluations | true per 10k evals | selection accuracy |
|---|---|---|---|---|
| supplied | 7.88 | 28800 | 2.73 | 1.00 |
| oracle | 7.88 | 28800 | 2.73 | 1.00 |
| frozen | 0.12 | 28800 | 0.04 | 0.00 |
| screen_1200x1 | 6.96 | 33600 | 2.07 | 0.88 |
| screen_1200x2 | 6.04 | 38400 | 1.57 | 0.75 |
| screen_1200x4 | 5.62 | 48000 | 1.17 | 0.71 |
| screen_1200x8 | 5.46 | 67200 | 0.81 | 0.71 |

The screen peaks at **0.88** selection accuracy and **never** reaches the 0.90 bar. Every meta-budget is less efficient than simply supplying the repair: the best screen (M=4,800) returns **2.07** true per 10k evaluations against **2.73** for the supplied arm.

## What this establishes
1. **More meta-evaluation does not buy identification.** Accuracy is 0.88, 0.75, 0.71, 0.71 as M rises — the gates are too close in expected yield and the 60-row proxy is too noisy; extra meta-dev worlds overfit rather than resolve.
2. **Discovery is never economic on this substrate.** The supplied repair sits at the oracle ceiling, so a screen can at best tie on true components and always loses on evaluations.
3. **The best gate does vary by regime** (m100 / n24 / m125 across the exploratory sweep), which is the only route to recurring value — but only a *conditioned* policy could exploit it, and that is a new experiment.

**Level E remains NOT ESTABLISHED.** The repair must be supplied; learning it from these outcomes does not pay.

## Limits
Constructed world; operator-declared gate library; four meta-budget levels; proxy is a 60-row re-measurement; one host; record-level verification; engine source withheld.
