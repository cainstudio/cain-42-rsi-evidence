# E243 — Knowledge Organism Report (Track A, Gate G04)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

E243 implements the full knowledge lifecycle (`PROPOSE → VALIDATE → ADMIT → RETAIN → RETRIEVE → TRANSFER → REVALIDATE → REVISE/RETIRE`) with 2-tier hierarchical abstraction compression (2-op → 4-op), shift invalidation, and witness-verified poisoning rejection inside SQLite WAL `KnowledgeOrganism`.

- **Poisoning Rejection:** `90/90` adversarial poison injections rejected (100%).
- **Restart Hash-Chain Integrity:** `restart_chain_ok = True` across all 3 salts.
- **Shift Invalidation:** Superseded stage rules retired on S7/S8 environment shifts (`lifecycle_revisions = [2, 2, 2]`).

## 10-Policy + 2× Compute Head-to-Head (8-Stage Depth-6 Hierarchical Curriculum)

| Memory Policy | salt_main | salt_rep1 | salt_rep2 | Pooled Total |
|---|---|---|---|---|
| `hybrid_knowledge_organism` | 35/60 | 41/60 | 37/60 | **113/180** |
| `causal_procedural` | 35/60 | 39/60 | 37/60 | **111/180** |
| `hierarchical_abstraction` | 35/60 | 46/60 | 35/60 | **116/180** |
| `contradiction_aware` | 30/60 | 33/60 | 36/60 | **99/180** |
| `retrieval_ranked` | 29/60 | 33/60 | 36/60 | **98/180** |
| `utility_ranked` | 25/60 | 32/60 | 34/60 | **91/180** |
| `recency_weighted` | 27/60 | 29/60 | 33/60 | **89/180** |
| `fifo_memory` | 34/60 | 30/60 | 35/60 | **99/180** |
| `replace_oldest` | 29/60 | 29/60 | 35/60 | **93/180** |
| `naive_accumulation` | 27/60 | 31/60 | 33/60 | **91/180** |
| `compute_2x_scratch` | 31/60 | 29/60 | 36/60 | **96/180** |
