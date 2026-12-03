# E166 external review package

Status: **EXTERNAL REVIEW: NOT COMPLETED.** No reviewer has been engaged. This package is what a reviewer who did not
design, implement or run E166 would need. FIRME AI CORPORATION · CAIN-42 · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

## What to check

1. **Preregistration before data.** `E166_PREREGISTRATION.json` and `E166_PREREGISTRATION_FREEZE.json` (frozen commit,
   timestamp) precede every `raw/campaign_*/record.json` `started_at`; `E166_SALT_COMMITMENT.json` precedes the run and
   `E166_SALT_REVEALED.json` matches it.
2. **Rescore everything.** `python3 -I verify_e166_offline.py .` rescores every sealed, adversarial, retention and fresh
   row from `keys/answer_key.json` with a separate implementation (standard library), recomputes the primary statistics,
   Holm, and the H2 verdict rule, and checks budgets, duplicates, collapse detection and the MCPGate decision chain.
3. **Challenge the design.** Read `E166_E165_FORENSIC_RECONSTRUCTION.md` and the preregistration's
   `construction_disclosures`: the same team wrote the tasks, the documents, P0, the patch library and the evaluator;
   the 2x-compute control cannot fix reading errors by construction; family C was written after the patch freeze by
   the same team. Decide whether the H2 and H3 conclusions survive those facts.
4. **Negative results.** `E166_NEGATIVE_RESULTS.md` lists every non-supported hypothesis unedited.
5. **Reproduce.** The research source is not published (owner directive). Selected experiments can be reproduced under
   NDA from the frozen commit: `python3 scripts/evolution166/replicate_e166.py <frozen_commit> <fresh_master_file> <out>`.

## Reviewer report

A reviewer's written findings would be published unedited beside this file as `EXTERNAL_REVIEW_REPORT.md`, signed by
the reviewer. None exists.
