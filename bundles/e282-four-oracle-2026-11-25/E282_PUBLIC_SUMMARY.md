# E282 public summary — a fourth oracle turns a lie into an abstention

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- **Two colluding oracles (same rows):** with three oracles they win 2-1, and the E281 protocol verified **0/24**
  rules. With four oracles the vote is 2-2 and the panel **abstains** — a fourth voice cannot be lied past.
- **The cost of abstention:** the learner still found the correct rule in **24/24** worlds, but its audit could
  confirm only **18/24**; the colluders' 20% lie rate makes too many audit rows tie.
- **The fix:** ask one external anchor **only on the disputed rows**. Verified rules rise to **22/24** at
  **0.47** anchor queries per learning label.
- **Safety:** 0 false rules accepted in **1,920** episodes. Abstention never became a lie.
- **Replication:** 19/24 on the second salt, below the preregistered 20; the verdict is **PARTIAL**, published with
  the miss intact.

**What it means:** the number of independent verifiers matters. Three cannot outvote two colluders; four turn their
agreement into a visible dispute, and a minimal outside check resolves only what is actually disputed.
