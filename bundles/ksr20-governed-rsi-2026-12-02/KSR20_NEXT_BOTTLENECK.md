# KSR-20 next bottleneck

**Measured.** The diagnosis genome (`shared,4,2`) is a stronger improver than the frozen
pair genome at the same per-generation budget: train 0.6063 vs
0.4071, transfer 0.3294 vs
0.2114. It is not materially below the twice-compute control
(0.5872) and uses 25.7% of its evaluations.

**The decisive negative.** The KSR-20 meta-step, which selects a genome by one-generation
development scoring, chose the old pair genome in most worlds and did not beat the diagnosis
genome (`B - F = -0.0870`) or the
compute-matched control (H07 NOT SUPPORTED).
Applying it every generation did not compound (H08 SUPPORTED);
causal memory did not beat shuffled memory (H09 SUPPORTED).

**Next lever.** The improver mechanism is not the binding constraint; the *selection signal* is.
The next experiment should build a selection signal that predicts sealed performance from
development evidence (paired, cross-fitted, or held-out) and test whether it recovers the
diagnosis genome reliably. That is a measurable, falsifiable next step, not another
meta-generation.

**Still open.** Cross-domain transfer (six domains), external reproduction (0 attestations),
and a real customer workload. None of these is claimed.
