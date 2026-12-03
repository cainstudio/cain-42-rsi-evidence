# HPX-1 - the headroom of per-question operator choice

Verdict: `HEADROOM_MEASURED_POLICY_SELECTION_UNREACHABLE` (4/4)

## Question

RTR-1 showed that routing between the control and the full capability cannot capture the oracle gap. HPX-1 widens the space to eight composable surface-operator sets and asks what the real per-question headroom is, and whether any deployable policy reaches it.

## Result (official CLADDER v1, held-out stories, salt 1)

BASE 0.5843 | FULL 0.8700 | per-type 0.8700 | LCB hybrid 0.8700 | majority-8 0.7182 | inert-skip 0.8700 at 0.831 applications | ORACLE 0.9642.

Per-question headroom over the full capability: **+0.0942**. Every deployable router lands at or below the fixed policy. The inert-skip router keeps accuracy and removes 16.9% of capability applications.

## The finding

The capability is at the deployable ceiling: the remaining headroom needs a per-question correctness signal the benchmark does not expose. Per-type selection, confidence-bound adoption and answer-agreement voting were all tested on real data and none beats applying the capability unconditionally. The only deployable win is to stop calling it where it is provably inert.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
