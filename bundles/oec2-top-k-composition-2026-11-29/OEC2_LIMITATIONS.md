# OEC-2 limitations (do not override)

- **Constructed boolean-function microcosm**; learner classes (STUMP, TREE2, X2, X3) are operator-designed.
- **The engine is withheld.** The auditor re-derives every hypothesis from exported rows and checks the
  manifest, salt commitment, prereg hash and Merkle root; it does not re-execute training.
- **Two salts on one host.**
- **ORACLE is X3 fitted on the sealed samples**, not a true upper bound: on two-group XOR environments X3
  is worse than X2, which is why the ORACLE column can sit below the arms.
- **Selection is a 40-sample validation pick among library members.** That resolution is now the measured
  bottleneck: on one salt adding X2 displaced a better incumbent. The exploratory decomposition reports
  which class was chosen; it does not fix the selector.
- **X3 was never admitted** in either salt, so the two-step chain (H4) is FAIL, and no ancestor row exists.
- **External review NOT OBTAINED.** Same team wrote the mechanisms, environments, campaign and auditor.
- 0 model calls, $0 API. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**