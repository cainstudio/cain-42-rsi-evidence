# OEC limitations (do not override)

- **Constructed environments.** Boolean decision trees over 8 features; depth-3 targets are the XOR of
  two or three trees over disjoint feature groups. This is a designed microcosm, not a customer task,
  not an external benchmark, and not a physical world.
- **The learner classes are operator-designed.** STUMP, TREE2, X2, X3 are written by the team. The
  organism selects and composes them; it does not invent a new learning algorithm.
- **The engine is withheld.** The public auditor re-derives every hypothesis from the exported rows and
  checks the manifest, salt commitment, prereg hash and Merkle root, but does not re-execute training.
- **Two salts on one host.** They are independent worlds, not independent operators.
- **The composition trigger is a real bottleneck.** In one salt the incumbent stump won the development
  holdout, so `candidate_for` returned no composition and the capability was never attempted. That is a
  measured property of this design, not a hidden success.
- **ORACLE is not a true upper bound.** It is X3 fitted on the same 80 sealed samples; on two-group XOR
  environments X3 is worse than X2, so the ORACLE column can sit below the arms.
- **v1 is preserved, not relabelled.** The first preregistered domain (residual boosting) had no
  headroom; the verifier refused every candidate and all arms were identical. It is a negative, kept in
  `artifacts/oec/v1/` and in the bundle as `OEC_V1_RESULT.json`.
- **External review NOT OBTAINED.** Same team wrote the mechanisms, the environments, the campaign and
  the auditor.
- 0 model calls, $0 API. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**