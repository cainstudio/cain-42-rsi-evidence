# MGT-1 — the materiality gate

Verdict: `MATERIALITY_GATE_REPAIRED`; hypotheses 20/20; sealed; model calls 0; external review NOT_OBTAINED.

## Question

CSP-3 reported that at delta=0.10 no arm separated a real improvement from noise. CTD's rule is `est - ZB*se > SESOI`, which tests whether the improvement is *more* than material. MGT-1 asks whether that boundary is a property of the effect or of the question the gate asks.

## Result

At delta=0.10 the old gate finds **0.10 / 0.12** true candidates (contrast) and 0.10 / 0.20 (common-mode). The guarded materiality gate finds **1.25 / 1.23** and 1.05 / 1.30.

Paired difference (guard - old): **+1.05** (CONFIRMED, MDE 0.27) and **+1.10** (CONFIRMED, MDE 0.28).

False promotions at delta=0.10: guard 0.10 / 0.05 and nulls 0.05 / 0.00 per world.

The same gate on the raw mean (no control variate) also beats the old gate, so the lever is the test, not the estimator. The naive repeated-look version is anti-conservative on the contrast null (1.25 / 0.88 false per world), which is why the repaired gate is evaluated once at the cap.

## What this does and does not establish

It establishes that CSP-3's SESOI boundary was produced by the gate's null hypothesis. It does **not** establish that delta >= SESOI can be certified: an effect exactly at the SESOI passes a point-estimate screen about half the time. The corrected gate tests `delta > 0` at family-wise alpha and additionally requires the point estimate to meet the margin.
