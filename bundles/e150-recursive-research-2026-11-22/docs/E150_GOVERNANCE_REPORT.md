# E150 Governance Report

CAIN-42 · FIRME AI CORPORATION · Evolution 150 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

| Control | Status |
|---|---|
| Researcher cannot read evaluator salts or hidden tasks | Separate module (`e150/evaluate.py`) and process; salts from `os.urandom` created in the evaluator, committed before use, revealed after signing |
| Researcher cannot change evaluator, thresholds, keys, promotion criteria | Frozen by hash in the preregistration; runner refuses on mismatch |
| Candidate cannot approve itself | Acceptance at meta level uses fresh dev problems; promotion decided only by the preregistered gate matrix |
| Hard compute bounds | Research cap 1,200, meta cap 130,000 task-evaluations; worst-case charging before each batch |
| Network | Confirmatory and replication evaluators run as `nobody` in an empty network namespace |
| Kill switch / MCPGate | Not in the execution path of this offline study (G17 PARTIAL) |
| Historical evidence | E145–E149 Merkle roots re-checked unchanged (G24) |
