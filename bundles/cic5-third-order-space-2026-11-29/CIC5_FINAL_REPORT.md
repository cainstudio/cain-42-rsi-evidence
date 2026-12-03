# CIC-5 — an enlarged process space, and why third order still does not appear

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `PROCESS_SELECTION_INHERITED`** · **5/5 gates** · third order: **NOT_DEMONSTRATED**

| process | accuracy (untouched salt) | mean fits | false promotions |
|---|---|---|---|
<tr><td>P0</td><td>1.0000</td><td>4.000</td><td>0</td></tr><tr><td>P1</td><td>0.9976</td><td>2.722</td><td>0</td></tr><tr><td>P2</td><td>0.9976</td><td>2.722</td><td>0</td></tr><tr><td>P3</td><td>0.9976</td><td>2.722</td><td>0</td></tr>

## Design
salt 0 (development) chose **gap_adaptive-02**; salt 1 (fresh outcomes) re-chose **gap_adaptive-02**; both were compared on salt 2,
which neither selection had seen. 15 genomes: five orderings (including a probe-adaptive stop) × three stops.

## Result
- The dev-selected process is at **0.9976** accuracy with **2.72** fits, against
  exhaustive **1.0000** at 4.00 and the hand process **0.9976** at 2.72.
- The fresh re-selection landed on the **same genome**; the oracle over all 15 genomes on salt 2 is the same
  genome again. Third-order improvement is **NOT DEMONSTRATED**, and the reason is now specific: the search
  space, not the meta-step, was already exhausted by development selection.
- Inheritance and governance hold: the process is registered, loaded by a fresh process, and reproduces exactly.

## Hypotheses
- **N1_DEV_PROCESS_CHEAPER**: `True`
- **N2_MATCHES_HAND**: `True`
- **N3_NO_FALSE_PROMOTION**: `True`
- **N4_PROCESS_INHERITED**: `True`
- **N5_GOVERNANCE**: `True`
- **N6_THIRD_ORDER**: `False`
- **N7_EXTERNAL_REVIEW**: `BLOCKED`

## What this changes
The next attempt must change the **process representation** — e.g. orderings learned from signed outcomes,
per-family policies, or a stopping rule fitted rather than chosen from a grid — because re-selecting inside a
fixed grid has been shown twice (CIC-4, CIC-5) to have no headroom.

