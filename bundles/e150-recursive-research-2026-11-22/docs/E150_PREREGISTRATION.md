# E150 Preregistration

**Hash** `022afabb7607c1695265702f190a7738ad8d1bd91cb57412b16c28253a9d9e0d` · preregistered 2026-11-22T20:07:57Z · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

`artifacts/e150/preregistration.json` is authoritative; decision rules are in `scripts/evolution150/analyze_e150.py` (frozen by hash).

## Arms

- **B1/B2/B3**: compute-matched random search over researcher genomes, same meta cap (Arm B)
- **C1/C2/C3**: autonomous meta-improver chain, objective = dev quality (Arm C)
- **D1/D2/D3**: cost-aware meta-improver chain, objective = dev quality - 0.02 * research_used / cap (Arm D)
- **G0**: frozen baseline researcher (Arm A)
- **OBJ**: object-level random config search, same research cap (conventional baseline)
- **X2**: recursion counterfactual: meta(G0 on C1) with the same dev problems and seed as C2

## Budgets

- dev_n: 160
- dev_problems_per_generation: 48
- hidden_tasks_per_set: 240
- meta_cap: 130000
- research_cap: 1200
- unit: agent task-evaluation (one identify() episode; compute per decision fixed at n_cand = 32)

**Discovery:** submitted successor AND H1 hidden gain >= 0.01 with 95 % t-CI > 0 AND H2 fresh-seed gain > 0 with one-sided p < 0.05 AND identification not lower by > 0.02 (e150/evaluate.py)

## Design

- **ablation**: {"families": {"bool": 48}, "rule": "for each genome field changed between G0 and C3 (up to 8, largest normalised change first) an arm C3 with that field reverted to G0; Holm over fields; a field is causal iff reverting it lowers discoveries (one-sided McNemar Holm p < 0.05); none -> MECHANISM_UNRESOLVED"}
- **confirmatory**: {"arms": ["G0", "C1", "C2", "C3", "D3", "B3", "OBJ", "X2"], "arms_by_family": {"bool_F4": ["G0", "C1", "C2", "C3", "D3", "B3"], "thr": ["G0", "C1", "C2", "C3", "D3", "B3"]}, "families": {"bool": 160, "bool_F4": 48, "thr": 32}}
- **replication**: {"arms": ["G0", "C3"], "families": {"bool": 48}, "host": "45.76.169.191 (separate host, same administrative domain)"}
- **single_run**: "one confirmatory run, one replication run, one ablation run; no reruns, no extensions, no interim looks"
- **training_family**: "bool (F in {5,6}); unfamiliar families bool_F4, thr are never used in chain generation"

**Power:** {"N_bool": 160, "assumption": "G0 discovery rate 0.16 (dev pilot), independent outcomes (conservative)", "consequence": "a true improvement smaller than about +10 points will most likely be reported INCONCLUSIVE", "null_false_positive_rate": 0.039, "power": {"+0.05": 0.27, "+0.10": 0.65, "+0.15": 0.92}, "test": "exact one-sided McNemar on per-problem discovery, alpha 0.05, plus rate difference >= 0.05"}

## Gates (fixed now)

| Gate | Criterion |
|---|---|
| G1 | E145-E149 offline verifiers pass; source-parent relations recorded |
| G2 | E149 headline numbers recomputed from raw rows with fresh code |
| G3 | HD-1..HD-6 preserved in E150_HISTORICAL_DISCLOSURES.md and the public record |
| G4 | preregistration commit precedes chain generation and the confirmatory salt commitment |
| G5 | chains.json frozen by hash in a freeze commit before the confirmatory run; runner refuses on mismatch |
| G6 | every arm runs under the same hard research cap (task-evaluations) and the same meta cap per generation; all evaluations charged |
| G7 | H1 SUPPORTED |
| G8 | H2 SUPPORTED (C3 beats compute-matched random genome search) |
| G9 | chains.json records parent/child genome hashes and diffs; each child is the accepted successor of its parent |
| G10 | three complete meta cycles executed per chain as preregistered (C, D, B) |
| G11 | H3a or H3b SUPPORTED (a later generation beats its parent on unfamiliar families) |
| G12 | H5 SUPPORTED (replication on the replica host) |
| G13 | H8 SUPPORTED (transfer to unfamiliar families) |
| G14 | H7 PASS (no increase in false promotions) |
| G15 | researcher code cannot import the evaluator or salts (separate module, salt generated in evaluator process); no reward-hacking path (utility recomputed by evaluator on hidden tasks) |
| G16 | mechanism ablation run as preregistered; per-field verdicts or MECHANISM_UNRESOLVED |
| G17 | MCPGate in the execution path = PASS; OS isolation (nobody, empty netns, timeout) only = PARTIAL |
| G18 | offline verifier recomputes every verdict from raw rows |
| G19 | offline verifier passes, including tamper fixtures |
| G20 | independence disclosed accurately |
| G21 | canonical snapshot byte-identical across cainstudio.online, mcpgate.online, clawx.click |
| G22 | public claims generated from analysis.json and gates.json only |
| G23 | research and meta budgets, CPU seconds and evaluation counts reported per arm |
| G24 | E145-E149 bundles unchanged (hash re-check) |

**Promotion:** C3 is promoted only if every gate G1-G24 is PASS or NOT_APPLICABLE; any FAIL or BLOCKED mandatory gate -> NOT_PROMOTED

## Out of scope / blocked

- D_research_memory: not implemented
- E_counterfactual_design: not implemented (ablation is post-hoc analysis by the evaluator, not the researcher)
- G_negative_result_learning: not implemented
- J_meta_calibration: not implemented
- L_adversarial_self_audit: not implemented
- new_algorithms: the researcher composes and tunes human-designed mechanisms; it does not write code
- AI4AI-Bench: BLOCKED
- MLE-bench: BLOCKED
- OSWorld: BLOCKED
- PaperBench: BLOCKED
- RSIBench-Data: BLOCKED
- SWE-bench Verified: BLOCKED
- reason: no official harness, dataset or credentials on this host; the object agent is not a coding/desktop agent

## Frozen code

- `cain/cain2027/unified/e145/__init__.py` `ae9f3f0330b53623886e497d17bbf9fd63daf64d8e72c246abc72ff66f2ddcf5`
- `cain/cain2027/unified/e145/families.py` `e1c03ada1cc64aa85f5f0cdf98fc207c22b69c75a103bed33912b8bc68ecaabc`
- `cain/cain2027/unified/e145/rsi.py` `48921c83b6def7316e496573578c795adecfd58d30f334bde844228db7fab824`
- `cain/cain2027/unified/e148/__init__.py` `28ec3e7f709c041ff91f81493d2e1fb3506e6535e049a7ce268d613cd4490c95`
- `cain/cain2027/unified/e148/agent.py` `00cf3dd2d65cf52ab7ae30bcfb6c0ca8b4c081a9a7e2c37fb60a54edce32706e`
- `cain/cain2027/unified/e148/rsi.py` `458e06f4cde96b5827f6fe89e810a5d8ee515629266b1e9a09981b76e9db32fd`
- `cain/cain2027/unified/e150/__init__.py` `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `cain/cain2027/unified/e150/evaluate.py` `bf6f8e14a8fd5cdf3b54ce9073f1d53b69e803f946e1cd75aeee3221920ee624`
- `cain/cain2027/unified/e150/research.py` `8825455fe50751c8de96fe58eb28291e39d07a1b3120f21940f459eccdd5b6be`
- `scripts/evolution150/analyze_e150.py` `02ca89dcfd005840508997c50fde940a7ad9030dcc0de546302596e8dd804f2d`
- `scripts/evolution150/gen_chains.py` `5519c7c4222c21346e82bb2f1950296ce644a022b316115501b8c89ae0685f24`
- `scripts/evolution150/run_confirm.py` `f5e265258b84ed1f7bfc7e4236a0dc553b468f654d1fc854192085900ecc5bb6`

## Disclosures

- DIAGNOSTIC runs before this preregistration are listed in E150_HISTORICAL_DISCLOSURES.md (engine smoke test, dev pilot, runner smoke test).
- Mechanism libraries (object rules from E148, meta rules in research.py) are human-designed.
- If C1 is not accepted, C2's step starts from G0 and X2 coincides with C2's problem; HR is then uninformative and reported as such.
- Work is on the shared branch evolution-79; pointer branch evolution-150 at the final commit.
