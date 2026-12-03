# E237 — RSI report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**E237 is not an RSI experiment.** It is the durable, governed substrate on which later RSI work can run without losing committed generations. This report states the RSI record as it actually stands, including the negatives.

## The ladder, with CAIN evidence

| Level | Question | CAIN evidence | Status |
|---|---|---|---|
| 1 Capability improvement | can it get better at tasks? | E202 equal-search library 105 vs 61; E203 final advantage 75 vs 52 on new families | **BOUNDED POSITIVE** (constructed) |
| 2 Learning improvement | can it learn better? | E172 self-selected process +0.0672, replicated +0.0773; E201 two steps (26/0, 24/0) | **BOUNDED POSITIVE** |
| 3 Research improvement | can it improve its research process? | E168 reader +0.2167 vs 2× search; E169 accepted reader +0.0303 quality, +0.0648 document accuracy, replicated | **BOUNDED POSITIVE** |
| 4 Improvement-engine improvement | does the improvement mechanism improve itself? | E172 selected a better process; E168 Q1 **NOT_TESTABLE**; E169 H9 **NOT_SUPPORTED** (no compounding); E163/E164 cross-family selection **CONTRADICTED** | **NOT ESTABLISHED** |
| 5 Recursive compounding | do improvements produce the next improvement across generations? | E184 two generations hold (strict 6→14→28 on 65 distinct tasks); E185: four generations do **not**; E203 H2 **NOT_SUPPORTED** (second step 0/0); E201 depth-4 search **wins** 24 vs 14 | **NOT ESTABLISHED** |
| 6 Sustained self-directed science | does it pick and pursue knowledge gaps over time? | E144 confirmatory underpowered; O4 **retracted**; O5 collective negative; E157 capability +0.0477 but RSI negative | **NOT ESTABLISHED** |

## What the strongest positive actually is

**E172:** starting from the organism's own earlier improvement process, an automated meta-search over a **designed policy space** selected a process that produced **+0.0672** better improvements on 40 fresh campaigns (95% CI 0.061–0.073, campaign-clustered 0.059–0.075), and **replicated at +0.0773** on 20 clean-archive separate-process campaigns with a new salt. It beat a random policy by +0.055 and held in all three domains.

**What it is not:** the policy space is designed by humans; the tasks are constructed; the starting point was the organism's own weaker process; it has not compounded over generations; the held-out wording family C tied at 0; there is no external reviewer. The correct wording is **"CAIN-42 improved its own improvement process — confirmed and replicated (bounded; designed policy space)."**

## The strongest negatives (kept)

- **E165:** a source patch improved development by +0.04…+0.23 and **degraded sealed** performance (−0.0409; paraphrase −0.0975; structure −0.1744). The 2×-budget frozen researcher dominated.
- **E167:** a model that **writes** source produced **no accepted change** in 6/6 campaigns.
- **E168:** reader RSI **NOT_ESTABLISHED** (candidate underpowered, p 0.086, rejected by the per-domain firewall).
- **E163/E164:** the selection signal does not predict cross-family performance; the E163 integration gain did not replicate (H1 INCONCLUSIVE); cross-interface transfer −0.1196.
- **E201:** the learned library loses to a matched depth-4 search (14 vs 24); E202 at equal budget reverses it (105 vs 61), so the E201 result is **search-budget-conditional**, not a refutation.
- **E203:** the final advantage generalizes; the **two-step curve does not**.

## What E237 contributes to RSI

- A durable generation boundary: a generation cannot be half-committed or committed twice after a crash.
- An independent stop: a kill switch is authoritative over the store, so a generation cannot slip through after a stop order.
- A per-generation permit: an improvement cannot execute without an explicit authorization bound to its parameters.

That is infrastructure for RSI, **not RSI**. The next RSI experiment should use it to test whether a preserved library or an improved process survives interruption and still beats its strongest control.

## Public wording

> CAIN-42's RSI results are early and bounded. It has a confirmed, replicated improvement of its own improvement process on a designed policy space, and two-step library compounding on constructed tasks. It has **not** demonstrated multi-generation compounding, cross-family selection, or an improvement that compounds over generations. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
