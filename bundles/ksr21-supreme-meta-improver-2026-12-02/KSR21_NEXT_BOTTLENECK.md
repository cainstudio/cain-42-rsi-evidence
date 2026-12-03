# KSR-21 — next bottleneck

The study narrows the programme to one measured obstacle and two support obstacles.

## 1. Selection-signal validity (primary)

The charged selector **loses 0.0113 capability** and the best arm is the same system with selection removed. The probe ranks operators on 12 held-out development tasks; that signal is too noisy, and its cost is charged. The bottleneck is not the number of operators — it is the **resolution of the evidence used to choose among them**. A selector should be judged by the decisions it changes, not by the probes it runs.

**Falsifiable next test:** at equal total budget, a selector whose probe uses a paired, variance-reduced estimate (common random numbers across operators) beats the no-selection arm by ≥0.03 on fresh salts, and the benefit survives when the probe cost is charged. If it does not, drop adaptive selection from the architecture.

## 2. Transfer power (secondary)

The held-out-family contrast is positive on both salts but underpowered (+0.0295, CI includes 0). The next run must be powered for a 5-point transfer effect, or it should report an informative null by design.

## 3. Evaluator independence (structural)

The evaluator recomputed 480 arm-world capabilities with **0 mismatches**, **0** sealed/dev overlap and **0** duplicate libraries, and the label-shuffle null was **0.0**. That is integrity, not independence: the same team wrote the engine and the evaluator. External reproductions remain **0**. This is a funding/relationship constraint, not a code constraint.

## What not to do next

Do not add generations, agents or compute and call it recursion. Do not tune the selector on the confirmatory salts. Do not publish a transfer claim from a CI that includes zero.
