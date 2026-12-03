# E245 — Executable Symbolic Research-Program AST Evolution Report (Track B, Gate G06)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- **Sandbox Self-Test:** `6/6` forbidden/malformed/oversized/deep ASTs rejected fail-closed.
- **Champion Initialization:** `CHAMPION_E243` (empirically verified strongest under equal compute — NOT weak G0).
- **AST vs Fixed Scalar Parameter Search (`greedy_param_search`):** 103/168 vs 96/168 (+15/-8, Δ=+0.042, 95% CI [-0.012, +0.095], p=1.05e-01) · Holm p = `0.334501266479`.
- **Promoted AST Structure (salt_main):** `{"op": "IfGt", "lhs": {"op": "Var", "name": "is_deep"}, "rhs": {"op": "Const", "val": 0.5}, "then": {"op": "Add", "a": {"op": "Mul", "a": {"op": "Const", "val": 1.55}, "b": {"op": "Var", "name": "macro_len"}}, "b": {"op": "Mul", "a": {"op": "Const", "val": 1.15}, "b": {"op": "Var", "name": "closeness"}}}, "else": {"op": "Add", "a": {"op": "Mul", "a": {"op": "Const", "val": 0.95}, "b": {"op": "Var", "name": "closeness"}}, "b": {"op": "Mul", "a": {"op": "Const", "val": 0.65}, "b": {"op": "Var", "name": "macro_len"}}}}`
