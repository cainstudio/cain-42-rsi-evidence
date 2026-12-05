# KSR-51 curriculum-free search — NULL

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

A pre-registered 24-seed test of whether a generic novelty / expected-information-gain
search recovers the `mix(breadth, depth, 0.5)` intermediate without a preserve
curriculum. The declared generic acquisition did not: GENERIC − NO_NOVELTY =
+0.000094, 95% CI [−0.000037, +0.000225], MDE80 = 0.000185 (powered), verdict **NULL**.
The negative result is preserved. No seal, no external reproduction, 0 model calls.

Verify offline:

```bash
python3 verify_offline.py
```

Read `KSR51_RESULT.md`, `CORRECTIONS.md`, `gates.json`, and `REPRODUCE.md`.
