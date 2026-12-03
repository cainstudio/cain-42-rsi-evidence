# Frontier Research Review — Algorithmic Foundations for CAIN-42

**Entity:** FIRME AI CORPORATION  
**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

This review surveys the strongest scientifically defensible, CPU-tractable methods selected for CAIN-42's seven cooperating intelligence engines under authorized local-compute constraints (no GPU, no unauthorized neural weight training, `$0.00` external API budget).

## 1. World Models & Active Causal Discovery (Engine 1)
- **Structural Causal Models & Pearl's Causal Hierarchy:** Distinguishing Level 1 (association $P(Y|X)$), Level 2 (intervention $P(Y|\text{do}(X=x))$), and Level 3 (counterfactual $Y_{x'}(u)$ via Abduction-Action-Prediction) is mathematically impossible from observational data alone whenever candidate graphs lie in the same Markov Equivalence Class (MEC).
- **Bayesian Experimental Design for Causal Discovery (Tong & Koller; Murphy; Hauser & Bühlmann; Tigas et al.):** Maintaining a posterior $P(G \mid \mathcal{D})$ over candidate DAGs using exact Bayesian Marginal Likelihood (Bayesian Ridge / Gaussian BGe-style score) and selecting the intervention $\text{do}(X_k=v)$ maximizing Expected Information Gain $\text{EIG}(k, v) = H(P(G)) - \mathbb{E}_{y}[H(P(G \mid y, \text{do}(X_k=v)))]$ exponentially reduces the number of interventions required to orient ambiguous edges compared to random or passive probing.
- **Distribution-Shift Detection & Model Revision:** Sequential change-point detection (Page-Hinkley / two-sided CUSUM on standardized predictive residuals) detects structural mechanism breaks online and triggers localized structural re-identification without discarding unaffected causal mechanisms.

## 2. Open-World Question Discovery & Value of Information (Engine 2)
- **Bayesian Value of Information (VOI / Howard; Frazier et al. Knowledge Gradient):** Pure uncertainty or entropy sampling fails catastrophically in open worlds containing high-entropy *unidentifiable* noise traps or expensive low-impact variables ("noisy TV problem", Burda et al.). Net VOI minus cost ($V(q) = \text{EIG}(q) \cdot \text{DecisionImpact}(q) + \text{TransferValue}(q) - \lambda \cdot \text{Cost}(q)$) naturally yields an optimal stopping boundary: **do not experiment when $\max_q V(q) \le 0$**.
- **Falsifiability & Confounder Screening:** Prior to spending experimental budget, proposals must declare competing hypotheses, falsification criteria, statistical power, and governance scope.

## 3. Continual Learning, Compositional Skills & Negative-Transfer Defense (Engine 3)
- **Catastrophic Forgetting & Stability–Plasticity Dilemma:** Naive online updates forget past tasks; frozen libraries cannot adapt. Anchor-regularized updates (EWC-inspired diagonal Fisher/precision penalty) combined with bounded exemplar rehearsal and explicit **compositional skill libraries** (structured preprocessing + interaction + calibrated estimator pipelines) preserve backward retention while enabling forward transfer.
- **Applicability Boundaries & Negative Transfer:** Blindly transferring a skill from an incompatible domain degrades performance (negative transfer). Measuring domain shift via standardized Mahalanobis / distributional distance and requiring validation improvement over scratch before accepting a transferred skill enables automatic **selective forgetting / rollback**.

## 4. Recursive Self-Improvement & Quality-Diversity Search (Engine 4)
- **Distinguishing Levels 1–4 of RSI:** Most claimed "self-improvement" is Level 1 (optimizing parameters on one task) or cherry-picked best-of-N search. Rigorous RSI requires:
  - **Level 2:** Improving the search/learning procedure itself under equal compute budget.
  - **Level 3 (Second-Order RSI):** Improving the meta-procedure that edits and selects improvement procedures, validated against a **2× compute predecessor control** and **random modification control**.
  - **Level 4:** Multi-generation compounding ($G_0 \to G_1 \to G_2 \to G_3$) that transfers to unseen task families and survives clean fresh-salt replication.
- **MAP-Elites Quality-Diversity (Mouret & Clune; Pugh et al.) & Explore-Then-Integrate:** Maintaining an illuminated archive of diverse high-performing mechanisms across behavioral niches prevents premature convergence to local optima and enables safe cross-lineage recombination — provided the *entire candidate population* (not just the best archive cell) is audited for winner's curse.

## 5. Collective Intelligence & Byzantine-Resistant Distributed Cognition (Engine 5)
- **Beyond Homogeneous Voting (Condorcet Jury Limits):** Majority vote fails when agents share correlated errors or when $f$ agents are Byzantine/poisoned. True collective advantage requires **epistemic diversity** (distinct specialist models: causal, symbolic, statistical, adversarial critic), **trimmed / coordinate-median / precision-weighted aggregation** (Blanchard et al. Krum / Yin et al. trimmed mean), and **disagreement-driven probing** that spends compute selectively on disputed instances.
- **Equal-Budget Discipline:** Every collective architecture must be compared against the single strongest agent and single agent with pooled memory at **identical total compute/sample budgets** (respecting CAIN's prior E425-L finding that equal-experience parity is the null hypothesis).

## 6. Independent Evaluation & Anti-Deception Science (Engine 6)
- **Preregistration, Sealed Salts, and Clean-Room Verification:** To prevent p-hacking, data leakage, and self-confirming evaluator loops, hypotheses and acceptance rules are hashed before execution, evaluation salts are committed prior to candidate freeze, multiple comparisons are corrected via **Holm–Bonferroni**, uncertainty is quantified via **paired nonparametric bootstrap CIs**, and **FAR/FRR** are empirically calibrated by injecting known-bad/noise candidates.

## 7. Persistent Governed Memory & Constitutional Safety (Engine 7 & OMEGA/MCPGate)
- **Memory Is Never Authority:** Separating epistemic state (signed, hash-chained SQLite WAL stores with explicit `grants_authority=false, executable=false`) from authorization state (Ed25519-signed, short-TTL, single-use **OMEGA SEAL** + **MCPGate** default-deny enforcement) guarantees that capability growth cannot silently escalate operational authority.
