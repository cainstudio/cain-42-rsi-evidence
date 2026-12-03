# E245 — Governance & Execution Security Report (Gate G18)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- Production `MCPTransparentInterceptor` (default-deny) + Ed25519 single-use permits + budget ledger (`3/500`) + emergency KILL fence.
- Adversarial Execution Red-Team: **`16/16` PASS** (`15/15` attacks blocked).
- AST Security Sandbox: **`6/6` malicious/malformed trees rejected**.
- Live Hosted MCPGate Preflight (`https://cainstudio.online/mcp`): **PASS** (`HTTP [200, 200]`, services discovered: `105`).
