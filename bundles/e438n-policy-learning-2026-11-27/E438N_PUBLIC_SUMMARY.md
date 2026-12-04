# E438-N — Learning the trust policy from verified experience

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `POLICY_LEARNING_PARITY_WITH_POISON_BOUNDARY_SUPPORTED`.** The cost frontier (E433-N) says which policy is cheapest. Here agents
learn it from trials in one governed memory, at an equal total trial budget.

| arm | regret | final policy accuracy |
|---|---|---|
| solo | 31448 | 100% |
| shared | 33932 | 100% |
| shared + verified admission | 33932 | 100% |
| shared + poisoned lesson | 706440 | — |

- **Parity, not speed:** at equal total trials the colony is within 8% of a solo learner; parallel
  exploration costs duplicate pulls.
- **The poison boundary:** an unverified insider claiming utility 5000 for `trust1` raises regret
  **21×**.
- **Verification is not a cost here:** re-executing a trial before admission leaves the regret
  unchanged in this deterministic microcosm, and it rejects the lesson.

**The finding:** learning the frontier policy is a single-learner job at equal budget; the governed
memory's value is the **admission check**, not parallel speed. The lesson must be verified or it
becomes the policy.
