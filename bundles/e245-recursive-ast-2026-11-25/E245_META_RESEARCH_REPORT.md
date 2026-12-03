# E245 — Meta-Research & Learning-to-Learn Generalization Report (Track D, Gate G10)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict (`H02_meta_research_transfer`):** **SUPPORTED**  
- vs Strong Hand-Designed: 101/120 vs 30/120 (+75/-4, Δ=+0.592, 95% CI [+0.492, +0.692], p=2.62e-18) · Holm p = `0.0`
- vs E243 Policy: 101/120 vs 23/120 (+79/-1, Δ=+0.650, 95% CI [+0.558, +0.733], p=6.70e-23) · Holm p = `0.0`
- vs Compute-Matched Adaptive: 101/120 vs 40/120 (+66/-5, Δ=+0.508, 95% CI [+0.400, +0.608], p=5.95e-15) · Holm p = `0.0`
- vs Greedy Policy: 101/120 vs 25/120 (+76/-0, Δ=+0.633, 95% CI [+0.550, +0.717], p=1.32e-23)
- Learned Strategy Operating Conditions & Failure Boundaries (`salt_main`): `{"broad_search": {"operating_condition": "partial_obs", "failure_boundary": "depth"}, "deep_abstraction": {"operating_condition": "depth", "failure_boundary": "misleading"}, "bayesian_falsify": {"operating_condition": "noise", "failure_boundary": "diminishing"}, "retire_and_replan": {"operating_condition": "shift", "failure_boundary": "noise"}, "active_do_probe": {"operating_condition": "partial_obs", "failure_boundary": "diminishing"}, "stop_and_reallocate": {"operating_condition": "diminishing", "failure_boundary": "depth"}}`
