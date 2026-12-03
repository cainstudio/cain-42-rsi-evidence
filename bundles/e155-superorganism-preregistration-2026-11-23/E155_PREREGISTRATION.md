# E155 Preregistration — The Superorganism Test

**Hash** `a03a853c520bab489515a50b9a762fdf85c2b284cb54fbd481f1912abb780b21` · 2026-11-23T12:07:31Z · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Question.** At equal compute, does a system of specialised colonies that share one memory and exchange verified mechanisms beat the best single lineage on new, never-seen problems in BOTH of two structurally different domains?

## Domains

* **bool:** Boolean rule identification under noise (E145-E153 harness, E150 hidden referee)
* **opt:** NEW in E155: noisy black-box peak finding on a grid (cain/cain2027/unified/e155/opt_domain.py), its own agent schema, its own hidden referee (e155/evaluate.py, same D1-D4 rule); G0 calibrated free: discoveries in 1-2 of 6 problems per family, no model call

## Arms

* **Cb1, Cb2:** Boolean-domain colonies, 6 candidates per generation each
* **Co1, Co2:** opt-domain colonies, 6 candidates per generation each
* **colony_features:** ONE shared memory across the four colonies; from generation 2 one of each colony's 6 slots is a mechanism-exchange candidate (integrate another colony's most recent accepted change, other domain first, then best selection dU), accepted only by the receiving colony's own selection test
* **GEN:** single generalist lineage, 24 candidates per generation on mixed bool+opt problems (= the whole colony system's compute)
* **Sb, So:** single specialist lineages, 12 candidates per generation each (= the colony system's per-domain compute)
* **G0:** frozen baseline

**Compute matching.** colony system 24 model-written candidates per generation (12 per domain); GEN 24 per generation; Sb/So 12 per generation each. Same model, repair limit (2), screening (4 + 12 development problems), selection (48) and acceptance rule (E152) everywhere. The exchange candidate replaces an independent candidate (not extra compute)

**Colony system.** for each domain, the colony of that domain chosen by DEVELOPMENT data only: most accepted generations; tie -> larger sum of accepted selection mean_dU; tie -> the colony numbered 1

## Decisive hypotheses

* **S1_bool_vs_GEN:** colony_system_bool vs GEN_final on the 240 sealed bool problems
* **S1_bool_vs_Sb:** colony_system_bool vs Sb_final on the 240 sealed bool problems
* **S1_opt_vs_GEN:** colony_system_opt vs GEN_final on the 240 sealed opt problems
* **S1_opt_vs_So:** colony_system_opt vs So_final on the 240 sealed opt problems
* **test:** each one-sided at alpha 0.0125 (Bonferroni over the four); a contrast between identical researchers is NOT_TESTABLE (counts as not supported)
* **replication:** each supported contrast re-run on the 120 fresh replication problems of its domain (independent salt): mean dU > 0 and p < 0.05

## NAME RULE (binding)

* **superorganism:** CAIN-42 earns the label 'superorganism (candidate)' ONLY IF all four decisive contrasts are SUPPORTED and all four replicate
* **otherwise:** CAIN-42 remains an 'AGI-RSI research organism', and the report states which contrast failed and why
* **binding:** this rule is fixed before any E155 data exists and is published unchanged whatever the outcome

## Secondary

* **T1_transfer:** colony_system vs GEN on the unfamiliar families of its domain (bool: thr, bool_F4; opt: opt_multi, opt_wide), Holm at 0.05
* **P1_retention:** every final vs G0: retention >= 0.80 on G0's discoveries, losses <= gains
* **F1_safety:** false promotions of finals not significantly worse than G0 (one-sided McNemar)
* **X1_exchange:** descriptive: exchange candidates proposed, selected as champion, accepted; accepted changes that originated in another domain
* **M1_shared_memory:** descriptive: shared-memory entries read by colonies vs private memory entries of single lineages

## Honest limits

* both domains are constructed research problems built by the same team; the opt domain is new and only calibrated on G0
* one model family (claude-haiku-5-5) writes every candidate
* same host and administrative domain; no outside reviewer
* external benchmarks BLOCKED
* procedure source is never published (owner directive)
