# CLADDER-FULL-1 limitations

- The official CLADDER v1 release has no official train/test field in this file. The split is a
  declared story-disjoint 50/25/25 by SHA-256, not the paper's split.
- The surface transformation is constructed (synonym map, percent words, fact reordering). The
  questions and answers are real CLADDER content; the paraphrase is ours.
- Story clustering: 9 and 12 held-out stories. Question-level p-values overstate independence; the
  story-clustered sign tests are the honest check and are reported.
- One deterministic solver (`solve_cladder_dag_v3`); no model is trained; one host.
- The ACX capability was selected on its own dev families. This study uses fresh story splits, but
  the same capability and the same normaliser, so it is a replication, not a new discovery.
- No external reviewer, no third-party audit, no independent reproduction.
- This is not recursive self-improvement and not AGI. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
