# ACX limitations

- CLADDER is a public benchmark and may be familiar to models, but the solver is a deterministic symbolic engine; no model weights are trained.
- The synonym map is finite, hand-specified and covers two families. It is not general language understanding.
- The normaliser leaves nine-fact multi-mediator questions untouched because the underlying E161 route does not handle them.
- Performance is measured on held-out stories and two paraphrase families, but the same team wrote the normaliser, hypotheses, evaluator and verifier.
- The two salts share one host and one dataset family. No external reviewer has signed an attestation.
- The per-query-type policy (H8) is a negative: it overfits the development query-type distribution.
- Operational activation is a 240-task replay, not a customer deployment. It demonstrates retrieval and application, not autonomous policy revision.
- The registry's promotion is local and self-signed; it is not an external certification.
