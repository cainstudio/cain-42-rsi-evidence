# E248 — Champion Selection Bias Audit (Gate G04)

**Entity:** FIRME AI CORPORATION · **Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## 1. Audit of E245 Champion Selection (`47/78` vs `37/78`)
In E245, `CHAMPION_E243` beat `CHAMPION_E240` on dev calibration tasks across all three salts:
- `salt_main`: `16/26` vs `13/26`
- `salt_rep1`: `15/26` vs `13/26`
- `salt_rep2`: `16/26` vs `11/26`
- Pooled: **`47/78` (`60.3%`) vs `37/78` (`47.4%`)**

### Findings on Selection Bias & Leakage Risk
1. **No Sealed-Task Label Leakage:** E245 generated dev (`_da/_dg/_dp`) and sealed (`_sa/_sg/_sp`) suites with distinct generator tags and disjoint problem instances; `CHAMPION_E243` also beat `CHAMPION_E240` on sealed (`95/168` vs `77/168`, `p < 1e-4`), confirming the selection was not pure overfitting.
2. **Two Methodological Vulnerabilities Identified:**
   - **Shared Salt Family:** E245 derived dev tasks from the same cryptographic salt bytes as sealed tasks (separated only by tag suffix). While cryptographically independent under BLAKE2b, cleaner methodological hygiene requires **completely distinct cryptographic salts** for `dev`, `calibration/validation`, and `sealed` confirmation.
   - **Aggregate-Only Selection Concealed Domain Regression:** Selecting solely on aggregate dev score (`47/78` vs `37/78`) masked that `CHAMPION_E243` had a higher `beam_width=18` that slightly trailed `CHAMPION_E240` on unseen `grid_ca` (`14/30` vs `17/30`). Similarly, E245's Gen-1 promotion accepted a `+3` dev POMDP gain while overlooking synthesis regressions on `grid_ca` and `bool_circuit`.

## 2. E248 Anti-Bias Champion Selection & Promotion Protocol
1. **Five Strictly Isolated Cryptographic Salts:** `dev_salt` (mutation feedback), `cal_salt` (champion selection & candidate promotion gate), and three independent sealed confirmation salts (`salt_main`, `salt_rep1`, `salt_rep2`).
2. **Three Immutable Reference Predecessors:** `CHAMPION_E240`, `CHAMPION_E243`, and `CHAMPION_E245` (`recursive_ast_with_knowledge` from E245) are all frozen in `E248_CHAMPION_REGISTRY.json` and evaluated symmetrically on `cal_salt` before sealed execution.
3. **Per-Domain Non-Regression Promotion Rule:** No candidate may be promoted during evolution unless it improves aggregate `cal_salt` score AND incurs **zero material per-domain regression** on `cal_salt` (`domain_delta >= 0` on held-out calibration domains).
4. **Winner's-Curse Protection:** Because evolutionary search evaluates multiple candidates per generation, all confirmatory p-values are measured strictly on the untouched `salt_main / salt_rep1 / salt_rep2` suites with full Holm-Bonferroni correction across every preregistered comparison.
