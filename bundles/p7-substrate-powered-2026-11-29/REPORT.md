# P-7 - the powered second substrate (OMEGA seal pending)

**Verdict: SELECTION_DOES_NOT_TRANSFER** . AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL . 0 model calls . external review NOT OBTAINED.

P-6 solved 0/16 on both arms. P-7 shortened the targets from 3 maps to 2 and raised the budget from 120 to 216.

| arm | mean delta | max held-out solved |
|---|---|---|
| UNPAIRED | +0.000 | 1 |
| PAIRED | +0.000 | 1 |

One arm solved exactly one held-out target, so the floor moved but did not clear. The paired rule does **not**
beat the unpaired rule here, and neither is positive. This is **not** evidence that the selection fix is
boolean-specific: at this power the test still cannot separate the rules. The finding is that the second
substrate needs a different channel (target identification from examples, or a small closed target set),
not more budget on the same channel.

## Limits
One substrate; 16 held-out targets; shortening the word changes the task, not only the power; one host; no
external reviewer; 0 independent reproductions.
