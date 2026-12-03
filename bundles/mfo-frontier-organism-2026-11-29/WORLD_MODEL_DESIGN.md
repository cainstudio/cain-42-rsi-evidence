# World-Model & Causal Intelligence Design (Engine 1)

**Entity:** FIRME AI CORPORATION  
**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## 1. Core Architectural Separation of Epistemic Levels

Engine 1 (`cain/maximum_frontier_organism/engine1_world_model.py`) explicitly enforces Pearl's 3-rung Causal Hierarchy plus distribution-shift awareness:

1. **Association / Correlation (`predict_observational`):** $P(Y \mid X=x)$ estimated via regularized predictive models. Explicitly tagged `epistemic_level="CORRELATION"`.
2. **Intervention (`predict_interventional`):** $P(Y \mid \text{do}(X_k = v))$ computed by **graph surgery** — deleting all incoming structural edges $\text{Pa}(X_k)$ into node $X_k$, clamping $X_k := v$, and forward-propagating posterior expectations and epistemic+aleatoric variances in topological order across the Bayesian posterior over candidate DAGs $P(G \mid \mathcal{D})$.
3. **Counterfactual (`predict_counterfactual`):** $Y_{\text{do}(X_k = v)}(x^{\text{obs}})$ computed via exact **Abduction → Action → Prediction**:
   - **Abduction:** Infer exogenous noise vector $\hat{u}_j = x_j^{\text{obs}} - \hat{f}_j(x_{\text{Pa}(j)}^{\text{obs}})$ for every node $j$.
   - **Action:** Replace structural equation for $X_k$ with constant $X_k := v$.
   - **Prediction:** Propagate in topological order using inferred $\hat{u}_j$ for all non-intervened nodes.
4. **Epistemic Tagging:** Every prediction carries `epistemic_level`, `posterior_entropy`, `expected_mean`, `predictive_std`, `is_memorized_rule`, and `mechanism_source`.

## 2. Bayesian Structural Causal Model Posterior & Active Intervention Design

- **Candidate DAG Space:** Given $d$ variables, Engine 1 constructs a pruned skeleton via partial-correlation independence screening (PC-style skeleton) and enumerates candidate consistent DAG orientations (including Markov-equivalent chains, forks, and colliders).
- **Exact Bayesian Marginal Log-Likelihood Scoring:** Each node's structural mechanism $X_j = w_j^\top \phi(X_{\text{Pa}(j)}) + \epsilon_j$ (supporting both linear and nonlinear quadratic/interaction basis $\phi$) is scored via closed-form Bayesian linear/basis-function marginal likelihood (evidence), respecting interventional masks (intervened rows are excluded from node $j$'s likelihood because $X_j$ was forced externally!).
- **Active Discriminating Intervention (`select_discriminating_intervention`):** For each candidate intervention $\text{do}(X_k = v)$, Engine 1 computes the Expected Information Gain (mutual information between the predicted post-intervention distribution across posterior DAGs and the DAG identity $G$), approximated via Monte Carlo / Gauss-Hermite predictive mixtures across top posterior DAGs:
  $$\text{EIG}(k, v) = H\!\left(\sum_g P(G=g) p(Y \mid \text{do}(X_k=v), g)\right) - \sum_g P(G=g) H\!\left(p(Y \mid \text{do}(X_k=v), g)\right)$$
  This mathematically prefers interventions that **break Markov equivalence** (e.g., intervening on $B$ distinguishes $A \to B \to C$ from $A \leftarrow B \to C$ and $C \to B \to A$).

## 3. Pre-Experiment Predictions, Calibration, and Shift-Triggered Revision

- Before every intervention or observation batch, `record_prediction()` logs predicted mean & std.
- After observing the real outcome, `observe_and_revise()` computes standardized z-scores $z = (y - \hat{\mu})/\hat{\sigma}$, updates two-sided **CUSUM** shift statistics $S^+_t, S^-_t$, records empirical 95% interval coverage and NLL/RMSE, and when $|S_t| > h_{\text{shift}}$ triggers localized **structural revision** (re-weighting recent post-shift data and re-scoring DAGs).

## 4. Two-Tier Experimental Evaluation Plan

1. **Constructed SCM Environments (explicitly labeled `CONSTRUCTED_SCM`, never called external benchmarks):**
   - Fresh randomly generated 5-node and 6-node linear & nonlinear SCMs across 2 independent sealed salts (`primary`, `replication`), including:
     - Markov-equivalent chains/forks/colliders,
     - Confounded treatment-outcome graphs (where correlation predicts the *wrong sign* of intervention!),
     - Abrupt mid-stream structural mechanism shifts (measuring shift detection & recovery),
     - Cross-graph transfer & mismatched-graph negative transfer tests.
   - Arms: `CORRELATION_ONLY`, `PASSIVE_OBSERVATIONAL_DAG`, `RANDOM_INTERVENTION`, `ACTIVE_BAYESIAN_SCM`.
2. **Real Non-Constructed Data Shift Benchmarks (`REAL_EXTERNAL_UCI` & `REAL_HOST_TRAFFIC`):**
   - Real UCI Diabetes & Breast Cancer datasets under covariate/subgroup domain shifts, plus real Traefik HTTP traffic latency/error prediction across chronological day shifts from `/app/data/traffic/traffic.db`, measuring OOD predictive error, calibration (95% coverage & Brier/NLL), and shift-triggered adaptation vs static correlation baselines.
