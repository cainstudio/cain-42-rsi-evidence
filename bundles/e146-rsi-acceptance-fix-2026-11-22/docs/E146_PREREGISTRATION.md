# E146 Preregistration — Does governed self-improvement work once the acceptance rule is fixed?

CAIN-42 · FIRME AI CORPORATION · Evolution 146 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Code SHA-256 (e146/{families,rsi,director,tstat}.py + e145/{families,rsi}.py): `b1235519c5b2893dc2035ee340719a9addfd9c8e05255f0dd4a2825daefa9767`.
Engine: the E141 durable engine, isolated instance `/root/.cain-e146` (fresh evaluator key and salt). Written and
committed before any E146 unit runs.

## 1. Why

E145's RSI lineage promoted 11 of 96 candidates, yet the final configs scored below G0 on mean (−0.029, 95% CI
entirely below 0). The promotion rule (a per-task sign test) rewarded configs that stop early and identify the
mechanism less often (post-hoc diagnosis in E145 `verification/rsi_diagnosis.json`). E146 asks one question: **with
an acceptance rule that measures the objective, does the same lineage improve the agent?**

## 2. What is held fixed (identical to E145)

G0, the parameter space, the improvers (6 `fixed` + 6 `adaptive` branches), K = 6 proposals screened on 24 dev
tasks per generation, n_cand = 32 (fixed compute per decision), 8 generations + 1 final audit per branch, the
dev/hidden/unfamiliar task generators, the score (identified − 0.3 × experiments used / budget), 120-task final audits.

## 3. What changes (the treatment)

Promotion iff on **80** salted hidden tasks (E145: 40): (a) mean(child − parent) > 0, paired one-sided t-test
p < 0.05; (b) identification rate(child) ≥ identification rate(parent) − 0.02; (c) unfamiliar-domain mean delta
≥ −0.02; (d) dev mean improved. (b)–(d) are the E145 criteria (b is new); (a) replaces the sign test.

## 4. Hypotheses and tests

* **H1 (primary).** Across the 12 final audits, the mean gain of the final config over G0 (120 fresh hidden tasks
  each) is positive: one-sample one-sided t-test over the 12 branch means, alpha = 0.05. SUPPORTED iff mean > 0 and
  p < 0.05; CONTRADICTED iff mean < 0 and the reverse test p < 0.05; otherwise INCONCLUSIVE. The sign test over
  branches is reported alongside.
* **H1b.** Mean identification rate of the final configs is ≥ G0's − 0.02 (non-inferiority, reported as a check).
* **H1c.** E146 branch gains exceed E145 branch gains (one-sided Mann–Whitney U, 12 vs 12, permutation p from
  200,000 seeded permutations, seed 146).
* **H1d.** Transfer: mean unfamiliar-domain gain of the final configs over G0 ≥ −0.02.
* Reported without a test: per-generation contrasts child − parent, child − random child (selection),
  parent with 2x compute − parent (compute), child − parent with 2x compute; promotion counts per improver.
* **H2 (meta-RSI, conditional).** Only if H1 is SUPPORTED will a follow-up (E146b) let the improver's own
  parameters be improved. It is not run in this campaign.
* **H3 (re-tests).** Five E145 families re-run with two implementation fixes: per-arm common random numbers
  (`e146_hidden_goal`, `e146_causal_intervene`, `e146_bestarm`, `e146_hypothesis`) and a CUSUM refit window of
  at least 8 points (`e146_revision`). Same hypotheses, grids, held-out cells and budgets as E145; per family 40
  primary + 12 held-out + 8 replication units + 1 adversarial audit (not counted). Test: one-sided sign test over
  primary unit means, **Holm across the 5 families**; held-out reported separately. Prediction recorded now: the
  four CRN families keep their E145 direction; revision is open (E145 CONTRADICTED).

## 5. Schedule and size

RSI: 12 × 8 + 12 = 108 units. Re-tests: 5 × 60 = 300 units. Total 408 valid units (+5 audits). Fixed schedule, no
adaptive allocation, no optional stopping: the analysis runs once, when every unit is complete.

## 6. Outside check

A reviewer kit (bundle + one-command verifier + reproduction command) is published with the results. Its status is
BLOCKED until a named party outside the team runs it; E146 does not claim external verification.

## 7. Labels

Nothing in E146 changes them. A SUPPORTED H1 would be bounded RSI on one constructed agent, not established RSI.
