# CAIN-42 Evolution 280 — Honest Failures, Credit-Exhaustion Audit & Scope Limits

**Legal Entity:** FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

1. **Shared Host Anthropic Key Credit Exhaustion (`14:12:20Z`, `req_011ChPnfyFoWPHZobmLuA8q7`):** E280 spent `$0.3246` across `167` live Claude Haiku 4.5 calls (`156/164` official HumanEval) before Anthropic returned HTTP 400 `"Your credit balance is too low"` due to concurrent sibling sessions sharing the same host Anthropic key. LLM tracks for `ARC-AGI-2` and `LiveCodeBench v6` halted fail-closed (`BLOCKED_CREDIT_EXHAUSTED`) and are NOT fabricated.
2. **ARC-AGI-2 Holdout Difficulty (`47/1,000` train vs `0/120` public-eval):** Pure `$0.00` zero-LLM object-centric DSL solved `47` real official ARC-AGI-2 training tasks (`90.4%` test precision when train matched), but `0/120` on the harder ARC-AGI-2 public-eval holdout.
3. **CLadder v1 Remaining `626 / 10,560` Misses (`5.93%`):** Concentrated in complex multi-clause natural-language `det-counterfactual` (`268` misses) and edge-case `backadj` sets (`132` misses).
4. **Remaining Blocked Suites (`G23 = PARTIAL`, `G24 = PARTIAL`):** `SWE-bench Pro`, `OSWorld-Verified`, `METR`, and independent third-party human review remain honestly incomplete.
