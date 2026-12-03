# LEV-E1 — does repairing the evaluation rule produce better subsequent improvements?

Verdict: `LEVEL_E_COMPOUNDING_SUPPORTED`; hypotheses 12/12.

Generation-2 success — salt 1: {'material_guard': 0.5, 'old': 0.025, 'oracle': 1.0, 'random': 0.0333}; salt 2: {'material_guard': 0.425, 'old': 0.05, 'oracle': 1.0, 'random': 0.0833}.

True components inherited — salt 1: {'material_guard': 1.2167, 'old': 0.0917, 'oracle': 3.0, 'random': 0.1333}; salt 2: {'material_guard': 1.075, 'old': 0.1, 'oracle': 3.0, 'random': 0.2417}.

Paired (material - old): +0.475 (CONFIRMED, MDE 0.128) and +0.375 (CONFIRMED, MDE 0.124).

Both arms run the same campaign in the same world at the same 4,800-evaluation cap; only the promotion rule differs. Generation 2 is a held-out task requiring a true component; it is solved only if the process inherited that component.
