# RTR-1 - truth-free routing of a real capability

Verdict: `WASTE_REMOVING_ROUTER_SUPPORTED` (5/5)

## Question

SIA-7 measured that the ACX capability adds +0.858 where the control solver is wrong and breaks -0.127 where it is right, and that an oracle router using the answer would reach 0.942. Without the answer, can a router capture that gap, and can it at least stop wasting capability calls where the capability is inert?

## Result (official CLADDER v1, held-out stories)

BASE 0.5843 | FULL 0.8700 | NOOP router 0.8700 at 0.831 applications | QTYPE_SELECT 0.8700 at 1.000 | ORACLE ceiling 0.9418.

Skipped query types (developed on dev stories only): backadj, collider_bias. The router removes 16.9% of capability applications at identical accuracy. No truth-free router beats unconditional application.

## The two findings

1. **Waste is removable.** Query types where the capability is provably inert can be skipped with no accuracy loss: a real efficiency win with a measured size on this benchmark.
2. **The oracle gap is not reachable without a correctness signal.** Every truth-free router lands at or below FULL; the 7.2-point oracle gap needs information this benchmark does not expose. That is a decisive negative for the tempting route, and it is the reason the next cycle must build a router on an actual confidence signal rather than on surface agreement.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
